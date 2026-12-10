import json
import math
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from backend.auth import get_current_user, get_optional_user
from backend.database import get_db
from backend.schemas import WishlistToggleRequest

router = APIRouter(prefix="/api", tags=["vehicles"])

def serialize_vehicle(row):
    item = dict(row)
    for name in ("daily_rate", "security_deposit", "damage_threshold", "extra_km_rate", "chauffeur_daily_fee"):
        if item.get(name) is not None:
            item[name] = float(item[name])
    if isinstance(item.get("turntable_frames"), str):
        try: item["turntable_frames"] = json.loads(item["turntable_frames"])
        except (TypeError, ValueError): item["turntable_frames"] = []
    return item

@router.get("/vehicles")
def list_vehicles(category: Optional[str] = Query(None), tier: Optional[str] = Query(None),
    drive_mode: Optional[str] = Query(None), seats: Optional[str] = Query(None), min_seats: Optional[int] = Query(None, ge=1),
    max_rate: Optional[float] = Query(None, gt=0), body_style: Optional[str] = Query(None),
    vehicle_class: Optional[str] = Query(None), fuel_type: Optional[str] = Query(None),
    transmission: Optional[str] = Query(None), brand: Optional[str] = Query(None),
    model_name: Optional[str] = Query(None), city: Optional[str] = Query(None)):
    query = "SELECT * FROM vehicles WHERE approval_status='approved' AND is_active=TRUE"
    params = []
    for col,value in (("category",category),("tier",tier),("fuel_type",fuel_type),("transmission",transmission),("brand",brand),("model_name",model_name),("home_city",city)):
        if value: query += f" AND {col}=%s"; params.append(value)
    if drive_mode == "self_drive": query += " AND category!='tourist_bus'"
    elif drive_mode == "chauffeur": query += " AND category!='two_wheeler'"
    for col,raw,is_int in (("body_style",body_style,False),("vehicle_class",vehicle_class,False),("seats",seats,True)):
        if raw:
            vals=[x.strip() for x in raw.split(",") if x.strip()]
            if vals:
                if is_int: vals=[int(x) for x in vals]
                query += f" AND {col} IN ({', '.join(['%s']*len(vals))})"; params.extend(vals)
    if min_seats is not None: query += " AND seats>=%s"; params.append(min_seats)
    if max_rate is not None: query += " AND daily_rate<=%s"; params.append(max_rate)
    query += " ORDER BY vehicle_id"
    with get_db() as conn:
        cur=conn.cursor(dictionary=True);cur.execute(query,tuple(params));rows=cur.fetchall();cur.close()
    return [serialize_vehicle(x) for x in rows]

@router.get("/vehicles/{vehicle_id}")
def get_vehicle(vehicle_id:int):
    with get_db() as conn:
        cur=conn.cursor(dictionary=True);cur.execute("SELECT * FROM vehicles WHERE vehicle_id=%s AND is_active=TRUE",(vehicle_id,));row=cur.fetchone();cur.close()
    if not row:raise HTTPException(status_code=404,detail="Vehicle not found")
    return serialize_vehicle(row)

@router.get("/vehicles/{vehicle_id}/availability")
def check_availability(vehicle_id:int,start_at:datetime,end_at:datetime):
    if end_at<=start_at:raise HTTPException(status_code=422,detail="Drop-off must follow pickup")
    with get_db() as conn:
        cur=conn.cursor(dictionary=True)
        cur.execute("SELECT vehicle_id FROM vehicles WHERE vehicle_id=%s AND is_active=TRUE AND approval_status='approved'",(vehicle_id,))
        if not cur.fetchone():cur.close();raise HTTPException(status_code=404,detail="Vehicle not found")
        cur.execute("""SELECT booking_id FROM bookings WHERE vehicle_id=%s AND status IN ('confirmed','active')
            AND COALESCE(pickup_at,TIMESTAMP(start_date,COALESCE(pickup_time,'10:00:00'))) < %s
            AND COALESCE(dropoff_at,TIMESTAMP(end_date,COALESCE(dropoff_time,'10:00:00'))) > %s LIMIT 1""",(vehicle_id,end_at,start_at))
        occupied=cur.fetchone() is not None;cur.close()
    return {"vehicle_id":vehicle_id,"available":not occupied}

@router.post("/vehicles/{vehicle_id}/view-360")
def log_view_360(vehicle_id:int,_user:Optional[dict]=Depends(get_optional_user)):
    with get_db() as conn:
        cur=conn.cursor();cur.execute("SELECT vehicle_id FROM vehicles WHERE vehicle_id=%s AND supports_360=TRUE",(vehicle_id,));found=cur.fetchone();cur.close()
    if not found:raise HTTPException(status_code=404,detail="360-degree media is not available for this vehicle")
    return {"vehicle_id":vehicle_id,"opened":True}

@router.get("/buses/ranked")
def list_buses_by_customer_rating():
    with get_db() as conn:
        cur=conn.cursor(dictionary=True)
        cur.execute("""SELECT v.*,u.full_name AS operator_name,COALESCE(r.avg_rating,0) AS avg_rating,
            COALESCE(r.review_count,0) AS review_count,COALESCE(b.completed_trips,0) AS completed_trips
            FROM vehicles v JOIN users u ON v.owner_id=u.user_id
            LEFT JOIN (SELECT vehicle_id,AVG(rating) AS avg_rating,COUNT(*) AS review_count FROM reviews GROUP BY vehicle_id) r ON r.vehicle_id=v.vehicle_id
            LEFT JOIN (SELECT vehicle_id,COUNT(*) AS completed_trips FROM bookings WHERE status='completed' GROUP BY vehicle_id) b ON b.vehicle_id=v.vehicle_id
            WHERE v.category='tourist_bus' AND v.approval_status='approved' AND v.is_active=TRUE
            ORDER BY avg_rating DESC,completed_trips DESC,v.vehicle_id""")
        rows=cur.fetchall();cur.close()
    for row in rows:
        row['avg_rating']=round(float(row['avg_rating']),2);row['rank_score']=round(row['avg_rating']+0.35*math.log1p(int(row['completed_trips'])),3)
        row['daily_rate']=float(row['daily_rate']);row['security_deposit']=float(row['security_deposit'])
    return sorted(rows,key=lambda x:(x['rank_score'],x['completed_trips']),reverse=True)

@router.post("/wishlists/toggle")
def toggle_wishlist(req:WishlistToggleRequest,current_user:dict=Depends(get_current_user)):
    with get_db() as conn:
        cur=conn.cursor(dictionary=True);cur.execute("SELECT wishlist_id FROM wishlists WHERE user_id=%s AND vehicle_id=%s",(current_user['user_id'],req.vehicle_id));row=cur.fetchone()
        if row:cur.execute("DELETE FROM wishlists WHERE wishlist_id=%s",(row['wishlist_id'],));saved=False
        else:cur.execute("INSERT INTO wishlists(user_id,vehicle_id) VALUES(%s,%s)",(current_user['user_id'],req.vehicle_id));saved=True
        conn.commit();cur.close()
    return {"vehicle_id":req.vehicle_id,"wishlisted":saved}

@router.get("/wishlists/my")
def my_wishlists(current_user:dict=Depends(get_current_user)):
    with get_db() as conn:
        cur=conn.cursor(dictionary=True);cur.execute("SELECT v.* FROM wishlists w JOIN vehicles v ON w.vehicle_id=v.vehicle_id WHERE w.user_id=%s ORDER BY w.created_at DESC",(current_user['user_id'],));rows=cur.fetchall();cur.close()
    return [serialize_vehicle(x) for x in rows]
