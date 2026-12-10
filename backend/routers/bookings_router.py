import math
import uuid
from datetime import date, datetime, time, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from backend.auth import get_current_user
from backend.database import get_db
from backend.schemas import BookingCreateRequest, QuoteRequest, ReviewCreateRequest

router=APIRouter(prefix="/api",tags=["bookings"])

def _window(start_date:date,start_time:time,end_date:date,end_time:time):
    start=datetime.combine(start_date,start_time);end=datetime.combine(end_date,end_time)
    if end<=start:raise HTTPException(status_code=422,detail="Drop-off must be after pickup")
    if start<datetime.now():raise HTTPException(status_code=422,detail="Pickup must be in the future")
    return start,end,max(1,math.ceil((end-start).total_seconds()/86400))

def _compute_quote(vehicle:dict,req:QuoteRequest)->dict:
    if vehicle['category']=='two_wheeler' and req.drive_mode!='self_drive':raise HTTPException(status_code=422,detail="Chauffeur mode is unavailable for two-wheelers")
    if vehicle['category']=='tourist_bus' and req.drive_mode!='chauffeur':raise HTTPException(status_code=422,detail="Tourist coaches require chauffeur-driven leasing")
    start,end,days=_window(req.start_date,req.pickup_time,req.end_date,req.dropoff_time)
    if days>=14:slab,discount_rate='holiday',.18
    elif days>=7:slab,discount_rate='weekly',.10
    else:slab,discount_rate='daily',0.0
    rate=float(vehicle['daily_rate']);base=round(rate*days,2);discount=round(base*discount_rate,2)
    chauffeur=round(float(vehicle.get('chauffeur_daily_fee') or (1500 if vehicle['tier']=='luxury' or vehicle['category']=='tourist_bus' else 800))*days,2) if req.drive_mode=='chauffeur' else 0.0
    delivery=350.0 if req.pickup_mode=='doorstep_delivery' else 0.0
    subtotal=round(max(0,base-discount)+chauffeur+delivery,2);gst=round(subtotal*.18,2);total=round(subtotal+gst,2)
    return {'vehicle_id':vehicle['vehicle_id'],'total_days':days,'lease_slab':slab,'drive_mode':req.drive_mode,'pickup_mode':req.pickup_mode,'pickup_city':req.pickup_city,'dropoff_city':req.dropoff_city,'pickup_at':start,'dropoff_at':end,'base_amount':base,'discount_amount':discount,'chauffeur_fee':chauffeur,'delivery_fee':delivery,'extra_charges':chauffeur+delivery,'subtotal':subtotal,'gst_rate':18,'gst_amount':gst,'total_amount':total,'security_deposit':float(vehicle['security_deposit']),'daily_rate':rate}

def _vehicle(conn,vehicle_id):
    cur=conn.cursor(dictionary=True);cur.execute("SELECT * FROM vehicles WHERE vehicle_id=%s AND is_active=TRUE AND approval_status='approved'",(vehicle_id,));v=cur.fetchone();cur.close()
    if not v:raise HTTPException(status_code=404,detail="Vehicle not found or not available")
    return v

@router.post('/bookings/quote')
def get_quote(req:QuoteRequest):
    with get_db() as conn:v=_vehicle(conn,req.vehicle_id)
    quote=_compute_quote(v,req);quote['pickup_at']=quote['pickup_at'].isoformat();quote['dropoff_at']=quote['dropoff_at'].isoformat();return quote

@router.post('/bookings',status_code=status.HTTP_201_CREATED)
def create_booking(req:BookingCreateRequest,current_user:dict=Depends(get_current_user)):
    if req.drive_mode=='self_drive' and (current_user.get('driving_license_status')!='verified' or current_user.get('govt_id_status')!='verified'):
        raise HTTPException(status_code=403,detail="Self-drive leasing requires an approved Driving License and Govt ID.")
    if req.drive_mode=='chauffeur' and current_user.get('govt_id_status')!='verified':
        raise HTTPException(status_code=403,detail="Chauffeur-driven leasing requires an approved Govt ID.")
    if current_user['role']=='operator' and current_user.get('permit_status')!='verified':raise HTTPException(status_code=403,detail="Operator permit approval is required before booking.")
    if req.pickup_mode=='doorstep_delivery' and not req.delivery_address:raise HTTPException(status_code=422,detail="Enter the doorstep delivery address")
    if not req.terms_accepted_at or req.terms_accepted_at>datetime.now().astimezone()+timedelta(minutes=5):raise HTTPException(status_code=422,detail="Lease terms must be accepted before checkout")
    with get_db() as conn:
        cur=conn.cursor(dictionary=True)
        try:
            conn.start_transaction()
            cur.execute("SELECT * FROM vehicles WHERE vehicle_id=%s AND is_active=TRUE AND approval_status='approved' FOR UPDATE",(req.vehicle_id,));v=cur.fetchone()
            if not v:raise HTTPException(status_code=404,detail="Vehicle not found or not available")
            quote=_compute_quote(v,req)
            cur.execute("""SELECT booking_id FROM bookings WHERE vehicle_id=%s AND status IN ('confirmed','active')
                AND COALESCE(pickup_at,TIMESTAMP(start_date,COALESCE(pickup_time,'10:00:00'))) < %s
                AND COALESCE(dropoff_at,TIMESTAMP(end_date,COALESCE(dropoff_time,'10:00:00'))) > %s FOR UPDATE""",(req.vehicle_id,quote['dropoff_at'],quote['pickup_at']))
            if cur.fetchone():raise HTTPException(status_code=409,detail="This vehicle is already committed for part of the selected time window")
            code=f"GS-{date.today().year}-{uuid.uuid4().hex[:6].upper()}";commission=round(quote['total_amount']*.10,2) if v['category']=='tourist_bus' else 0.0
            cur.execute("""INSERT INTO bookings(booking_code,user_id,vehicle_id,start_date,end_date,pickup_at,dropoff_at,pickup_time,dropoff_time,pickup_city,dropoff_city,total_days,drive_mode,pickup_mode,delivery_address,terms_accepted_at,lease_slab,base_amount,discount_amount,chauffeur_fee,delivery_fee,extra_charges,subtotal,gst_amount,total_amount,security_deposit,platform_commission,status)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'confirmed')""",
                (code,current_user['user_id'],req.vehicle_id,req.start_date,req.end_date,quote['pickup_at'],quote['dropoff_at'],req.pickup_time,req.dropoff_time,req.pickup_city,req.dropoff_city,quote['total_days'],req.drive_mode,req.pickup_mode,req.delivery_address,req.terms_accepted_at.replace(tzinfo=None),quote['lease_slab'],quote['base_amount'],quote['discount_amount'],quote['chauffeur_fee'],quote['delivery_fee'],quote['extra_charges'],quote['subtotal'],quote['gst_amount'],quote['total_amount'],quote['security_deposit'],commission))
            bid=cur.lastrowid;conn.commit()
        except HTTPException:conn.rollback();raise
        except Exception as exc:conn.rollback();raise HTTPException(status_code=500,detail="Unable to confirm the booking") from exc
        finally:cur.close()
    return {'booking_id':bid,'booking_code':code,'status':'confirmed','platform_commission':commission,**{k:(v.isoformat() if isinstance(v,datetime) else v) for k,v in quote.items()}}

@router.get('/bookings/my')
def my_bookings(current_user:dict=Depends(get_current_user)):
    with get_db() as conn:
        cur=conn.cursor(dictionary=True);cur.execute("SELECT b.*,v.brand,v.model_name,v.category,v.tier,v.image_url,v.registration_no FROM bookings b JOIN vehicles v ON b.vehicle_id=v.vehicle_id WHERE b.user_id=%s ORDER BY b.created_at DESC",(current_user['user_id'],));rows=cur.fetchall();cur.close()
    for row in rows:
        for key in ('base_amount','discount_amount','chauffeur_fee','delivery_fee','extra_charges','subtotal','gst_amount','total_amount','security_deposit','extra_km_charge','damage_estimate','lessee_liability','insurance_covered','deposit_refund','platform_commission'):
            if row.get(key) is not None:row[key]=float(row[key])
    return rows

@router.post('/reviews',status_code=status.HTTP_201_CREATED)
def create_review(req:ReviewCreateRequest,current_user:dict=Depends(get_current_user)):
    with get_db() as conn:
        cur=conn.cursor(dictionary=True);cur.execute("SELECT booking_id FROM bookings WHERE booking_id=%s AND user_id=%s AND vehicle_id=%s AND status='completed'",(req.booking_id,current_user['user_id'],req.vehicle_id))
        if not cur.fetchone():cur.close();raise HTTPException(status_code=404,detail="Completed booking not found")
        cur.execute("INSERT INTO reviews(booking_id,user_id,vehicle_id,rating,comment_text) VALUES(%s,%s,%s,%s,%s)",(req.booking_id,current_user['user_id'],req.vehicle_id,req.rating,req.comment_text));rid=cur.lastrowid;conn.commit();cur.close()
    return {'review_id':rid,'rating':req.rating,'comment_text':req.comment_text}
