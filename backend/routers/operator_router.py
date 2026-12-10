from fastapi import APIRouter, Depends, status
from backend.auth import require_roles
from backend.database import get_db
from backend.schemas import OperatorBusCreateRequest

router = APIRouter(prefix="/api/operator", tags=["operator"])


@router.post("/buses", status_code=status.HTTP_201_CREATED)
def add_operator_bus(
    req: OperatorBusCreateRequest,
    current_user: dict = Depends(require_roles("operator", "admin")),
):
    if current_user["role"] == "operator" and current_user.get("permit_status") != "verified":
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="An approved operator permit is required before adding a coach")
    damage_threshold = 15000.00 if req.tier == "luxury" else 5000.00
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO vehicles (
                owner_id, brand, model_name, registration_no, tier, category,
                fuel_type, transmission, seats, daily_rate, chauffeur_daily_fee, free_km_per_day,
                extra_km_rate, home_city, security_deposit, damage_threshold,
                current_odometer, next_service_odometer, supports_360, image_url,
                approval_status, is_active
            ) VALUES (%s, %s, %s, %s, %s, 'tourist_bus', %s, %s, %s, %s, 1500, 250, 12, %s, %s, %s, %s, %s, FALSE, %s, 'pending', FALSE)
            """,
            (
                current_user["user_id"], req.brand, req.model_name, req.registration_no,
                req.tier, req.fuel_type, req.transmission, req.seats,
                req.daily_rate, req.home_city, req.security_deposit, damage_threshold,
                req.current_odometer, req.next_service_odometer, req.image_url,
            ),
        )
        conn.commit()
        vid = cur.lastrowid
        cur.close()
    return {
        "vehicle_id": vid,
        "category": "tourist_bus",
        "drive_mode_enforced": "chauffeur",
        "seats": req.seats,
        "approval_status": "pending",
    }


@router.get("/dashboard")
def operator_dashboard(current_user: dict = Depends(require_roles("operator", "admin"))):
    uid = current_user["user_id"]
    with get_db() as conn:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT vehicle_id, brand, model_name, registration_no, tier, seats, daily_rate, home_city, approval_status, current_odometer, next_service_odometer "
            "FROM vehicles WHERE owner_id = %s AND category = 'tourist_bus'",
            (uid,),
        )
        buses = cur.fetchall()

        cur.execute(
            """
            SELECT b.booking_id, b.booking_code, b.start_date, b.end_date, b.pickup_time, b.dropoff_time, b.total_days,
                   b.total_amount, b.gst_amount, b.platform_commission, b.status,
                   v.brand, v.model_name
            FROM bookings b
            JOIN vehicles v ON b.vehicle_id = v.vehicle_id
            WHERE v.owner_id = %s AND v.approval_status='approved'
            ORDER BY b.created_at DESC
            """,
            (uid,),
        )
        bookings = cur.fetchall()
        cur.close()

    total_gross = sum(float(b["total_amount"]) for b in bookings if b["status"] != "cancelled")
    total_commission = sum(float(b["platform_commission"]) for b in bookings if b["status"] != "cancelled")
    net_payout = round(total_gross - total_commission, 2)

    for b in bookings:
        b["total_amount"] = float(b["total_amount"])
        b["platform_commission"] = float(b["platform_commission"])
    for bus in buses:
        bus["daily_rate"] = float(bus["daily_rate"])

    return {
        "buses": buses,
        "bookings": bookings,
        "summary": {
            "total_buses": len(buses),
            "total_bookings": len(bookings),
            "gross_revenue": round(total_gross, 2),
            "platform_commission_10pct": round(total_commission, 2),
            "net_operator_payout": net_payout,
        },
    }
