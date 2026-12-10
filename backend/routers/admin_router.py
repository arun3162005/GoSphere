from fastapi import APIRouter, Depends, HTTPException, status
from backend.auth import require_roles
from backend.database import get_db
from backend.schemas import KYCUpdateRequest, PickupRequest, ReturnRequest, ServiceResetRequest, VehicleCreateRequest, VehicleUpdateRequest

router=APIRouter(prefix="/api/admin",tags=["admin"])

@router.get('/analytics')
def analytics(_:dict=Depends(require_roles('admin'))):
    with get_db() as conn:
        cur=conn.cursor(dictionary=True)
        cur.execute("SELECT COUNT(*) total_vehicles FROM vehicles WHERE is_active=TRUE AND approval_status='approved'");vehicles=cur.fetchone()['total_vehicles']
        cur.execute("SELECT COUNT(*) active_bookings FROM bookings WHERE status='active'");active=cur.fetchone()['active_bookings']
        cur.execute("SELECT COUNT(*) completed_bookings FROM bookings WHERE status='completed'");completed=cur.fetchone()['completed_bookings']
        cur.execute("SELECT COALESCE(SUM(total_amount),0) revenue,COALESCE(SUM(platform_commission),0) commission FROM bookings WHERE status IN ('confirmed','active','completed')");money=cur.fetchone()
        cur.execute("SELECT COUNT(*) n FROM users WHERE driving_license_status='pending' OR govt_id_status='pending'");kyc=cur.fetchone()['n']
        cur.execute("SELECT COUNT(*) n FROM users WHERE permit_status='pending'");permits=cur.fetchone()['n']
        cur.close()
    return {'kpis':{'total_vehicles':vehicles,'active_bookings':active,'completed_bookings':completed,'total_revenue':float(money['revenue']),'total_commission':float(money['commission']),'pending_kyc':kyc,'pending_permits':permits}}

@router.get('/kyc-pending')
def pending_documents(_:dict=Depends(require_roles('admin'))):
    with get_db() as conn:
        cur=conn.cursor(dictionary=True)
        cur.execute("""SELECT user_id,full_name,email,role,'Driving_License' document_type,driving_license_url document_url,driving_license_status document_status FROM users WHERE driving_license_status='pending'
            UNION ALL SELECT user_id,full_name,email,role,govt_id_doc_type document_type,govt_id_url document_url,govt_id_status document_status FROM users WHERE govt_id_status='pending'
            UNION ALL SELECT user_id,full_name,email,role,'GST_Certificate' document_type,operator_permit_url document_url,permit_status document_status FROM users WHERE permit_status='pending' ORDER BY user_id""")
        rows=cur.fetchall();cur.close()
    for row in rows:
        if row.get('document_url'):
            row['document_url']=f"/api/auth/kyc/{row['user_id']}?doc_type={row['document_type']}"
    return rows

@router.patch('/kyc/{user_id}')
def decide_document(user_id:int,req:KYCUpdateRequest,_:dict=Depends(require_roles('admin'))):
    cols={'Driving_License':'driving_license_status','Aadhaar':'govt_id_status','Passport':'govt_id_status','GST_Certificate':'permit_status'}
    col=cols[req.doc_type]
    with get_db() as conn:
        cur=conn.cursor();cur.execute(f"UPDATE users SET {col}=%s WHERE user_id=%s AND {col}='pending'",(req.document_status,user_id))
        if cur.rowcount==0:cur.close();raise HTTPException(status_code=404,detail='Pending document not found')
        if req.doc_type!='GST_Certificate':
            cur.execute("UPDATE users SET kyc_status=CASE WHEN driving_license_status='verified' AND govt_id_status='verified' THEN 'verified' WHEN driving_license_status='rejected' OR govt_id_status='rejected' THEN 'rejected' ELSE 'pending' END WHERE user_id=%s",(user_id,))
        conn.commit();cur.close()
    return {'user_id':user_id,'doc_type':req.doc_type,'document_status':req.document_status}

@router.post('/vehicles',status_code=status.HTTP_201_CREATED)
def create_vehicle(req:VehicleCreateRequest,admin:dict=Depends(require_roles('admin'))):
    threshold=15000 if req.tier=='luxury' else 5000;frames=__import__('json').dumps(req.turntable_frames) if req.turntable_frames else None
    with get_db() as conn:
        cur=conn.cursor();cur.execute("""INSERT INTO vehicles(owner_id,brand,model_name,registration_no,tier,category,body_style,vehicle_class,fuel_type,transmission,seats,daily_rate,chauffeur_daily_fee,free_km_per_day,extra_km_rate,home_city,security_deposit,damage_threshold,current_odometer,next_service_odometer,supports_360,panorama_url,turntable_frames,image_url,approval_status,is_active)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'approved',TRUE)""",(admin['user_id'],req.brand,req.model_name,req.registration_no,req.tier,req.category,req.body_style,req.vehicle_class,req.fuel_type,req.transmission,req.seats,req.daily_rate,req.chauffeur_daily_fee,req.free_km_per_day,req.extra_km_rate,req.home_city,req.security_deposit,threshold,req.current_odometer,req.next_service_odometer,req.supports_360,req.panorama_url,frames,req.image_url));vid=cur.lastrowid;conn.commit();cur.close()
    return {'vehicle_id':vid,'damage_threshold':threshold,'approval_status':'approved'}

@router.patch('/vehicles/{vehicle_id}/approval')
def decide_vehicle(vehicle_id:int,approval_status:str, _:dict=Depends(require_roles('admin'))):
    if approval_status not in ('approved','rejected'):raise HTTPException(status_code=422,detail='Choose approved or rejected')
    with get_db() as conn:
        cur=conn.cursor();cur.execute("UPDATE vehicles SET approval_status=%s WHERE vehicle_id=%s AND category='tourist_bus'",(approval_status,vehicle_id))
        if cur.rowcount==0:cur.close();raise HTTPException(status_code=404,detail='Operator coach not found')
        conn.commit();cur.close()
    return {'vehicle_id':vehicle_id,'approval_status':approval_status}

@router.patch('/vehicles/{vehicle_id}')
def update_vehicle(vehicle_id:int,req:VehicleUpdateRequest,_:dict=Depends(require_roles('admin'))):
    updates=req.model_dump(exclude_unset=True)
    if not updates:raise HTTPException(status_code=422,detail='Supply at least one fleet field to update')
    assignments=', '.join(f"{column}=%s" for column in updates)
    with get_db() as conn:
        cur=conn.cursor();cur.execute(f"UPDATE vehicles SET {assignments} WHERE vehicle_id=%s",(*updates.values(),vehicle_id))
        if cur.rowcount==0:
            cur.execute('SELECT vehicle_id FROM vehicles WHERE vehicle_id=%s',(vehicle_id,))
            if not cur.fetchone():cur.close();raise HTTPException(status_code=404,detail='Fleet vehicle not found')
        conn.commit();cur.close()
    return {'vehicle_id':vehicle_id,'updated_fields':list(updates)}

@router.post('/bookings/{booking_id}/pickup')
def pickup(booking_id:int,req:PickupRequest,_:dict=Depends(require_roles('admin'))):
    with get_db() as conn:
        cur=conn.cursor();cur.execute("UPDATE bookings SET pickup_odometer=%s,status='active' WHERE booking_id=%s AND status='confirmed'",(req.pickup_odometer,booking_id))
        if cur.rowcount==0:cur.close();raise HTTPException(status_code=404,detail='Confirmed booking not found')
        conn.commit();cur.close()
    return {'booking_id':booking_id,'status':'active','pickup_odometer':req.pickup_odometer}

@router.post('/bookings/{booking_id}/return')
def settle_return(booking_id:int,req:ReturnRequest,_:dict=Depends(require_roles('admin'))):
    with get_db() as conn:
        cur=conn.cursor(dictionary=True);cur.execute("SELECT b.*,v.damage_threshold,v.free_km_per_day,v.extra_km_rate FROM bookings b JOIN vehicles v ON v.vehicle_id=b.vehicle_id WHERE b.booking_id=%s AND b.status='active' FOR UPDATE",(booking_id,));b=cur.fetchone()
        if not b:cur.close();raise HTTPException(status_code=404,detail='Active booking not found')
        pickup_odo=int(b['pickup_odometer'] or 0)
        if req.return_odometer<pickup_odo:cur.close();raise HTTPException(status_code=422,detail='Return odometer cannot be below pickup odometer')
        km=req.return_odometer-pickup_odo;free=int(b['total_days'])*int(b['free_km_per_day']);extra=max(0,km-free);km_fee=round(extra*float(b['extra_km_rate']),2);damage=round(req.damage_estimate,2);threshold=float(b['damage_threshold']);claim_fee=0.0
        if b['drive_mode']=='chauffeur':liability=0.0;insured=damage
        elif damage<=threshold:liability=damage;insured=0.0
        else:liability=threshold;claim_fee=1500.0;insured=max(0.0,damage-threshold)
        refund=round(max(0.0,float(b['security_deposit'])-km_fee-liability-claim_fee),2)
        cur.execute("UPDATE bookings SET return_odometer=%s,extra_km_charge=%s,damage_estimate=%s,lessee_liability=%s,claim_processing_fee=%s,insurance_covered=%s,deposit_refund=%s,status='completed' WHERE booking_id=%s",(req.return_odometer,km_fee,damage,liability,claim_fee,insured,refund,booking_id))
        cur.execute("UPDATE vehicles SET current_odometer=%s WHERE vehicle_id=%s",(req.return_odometer,b['vehicle_id']));conn.commit();cur.close()
    return {'booking_id':booking_id,'status':'completed','driven_km':km,'extra_km_charge':km_fee,'damage_estimate':damage,'damage_threshold':threshold,'lessee_liability':liability,'claim_processing_fee':claim_fee,'insurance_covered':insured,'deposit_refund':refund}

@router.post('/vehicles/{vehicle_id}/service-reset')
def reset_service(vehicle_id:int,req:ServiceResetRequest,_:dict=Depends(require_roles('admin'))):
    with get_db() as conn:
        cur=conn.cursor(dictionary=True);cur.execute('SELECT current_odometer FROM vehicles WHERE vehicle_id=%s',(vehicle_id,));v=cur.fetchone()
        if not v:cur.close();raise HTTPException(status_code=404,detail='Vehicle not found')
        if req.next_service_odometer<=int(v['current_odometer']):cur.close();raise HTTPException(status_code=422,detail='Next service interval must be above the current odometer')
        cur.execute('UPDATE vehicles SET next_service_odometer=%s WHERE vehicle_id=%s',(req.next_service_odometer,vehicle_id));conn.commit();cur.close()
    return {'vehicle_id':vehicle_id,'next_service_odometer':req.next_service_odometer}
