from datetime import date, datetime, time
from typing import List, Optional
from pydantic import BaseModel, Field

class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=160)
    password: str = Field(min_length=8)
    phone: Optional[str] = None
    role: str = Field(default="customer", pattern="^(customer|operator)$")
class LoginRequest(BaseModel): email: str; password: str
class KYCUpdateRequest(BaseModel):
    doc_type: str = Field(pattern="^(Driving_License|Aadhaar|Passport|GST_Certificate)$")
    document_status: str = Field(pattern="^(verified|rejected)$")
class WishlistToggleRequest(BaseModel): vehicle_id: int
class QuoteRequest(BaseModel):
    vehicle_id: int
    start_date: date
    end_date: date
    pickup_time: time = time(10, 0)
    dropoff_time: time = time(10, 0)
    pickup_city: str = "Kochi"
    dropoff_city: str = "Kochi"
    drive_mode: str = Field(default="self_drive", pattern="^(self_drive|chauffeur)$")
    pickup_mode: str = Field(default="hub_pickup", pattern="^(hub_pickup|doorstep_delivery)$")
class BookingCreateRequest(QuoteRequest):
    delivery_address: Optional[str] = None
    terms_accepted_at: datetime
class ReviewCreateRequest(BaseModel):
    booking_id: int
    vehicle_id: int
    rating: int = Field(ge=1, le=5)
    comment_text: str = Field(min_length=3, max_length=2000)
class VehicleCreateRequest(BaseModel):
    brand: str; model_name: str; registration_no: str
    tier: str = Field(default="standard", pattern="^(standard|luxury)$")
    category: str = Field(pattern="^(hatchback|sedan|suv|two_wheeler|tourist_bus)$")
    body_style: Optional[str] = None; vehicle_class: Optional[str] = None
    fuel_type: str; transmission: str; seats: int = Field(ge=1, le=60)
    daily_rate: float = Field(gt=0); security_deposit: float = Field(ge=0)
    current_odometer: int = Field(default=0, ge=0); next_service_odometer: int = Field(default=10000, gt=0)
    free_km_per_day: int = Field(default=250, ge=0); extra_km_rate: float = Field(default=12, ge=0)
    chauffeur_daily_fee: float = Field(default=800, ge=0); home_city: str = "Kochi"
    supports_360: bool = False; panorama_url: Optional[str] = None
    turntable_frames: Optional[List[str]] = None; image_url: str
class VehicleUpdateRequest(BaseModel):
    daily_rate: Optional[float] = Field(default=None, gt=0)
    security_deposit: Optional[float] = Field(default=None, ge=0)
    current_odometer: Optional[int] = Field(default=None, ge=0)
    next_service_odometer: Optional[int] = Field(default=None, gt=0)
    chauffeur_daily_fee: Optional[float] = Field(default=None, ge=0)
    free_km_per_day: Optional[int] = Field(default=None, ge=0)
    extra_km_rate: Optional[float] = Field(default=None, ge=0)
    home_city: Optional[str] = None
    is_active: Optional[bool] = None
class OperatorBusCreateRequest(BaseModel):
    brand: str; model_name: str; registration_no: str
    tier: str = Field(default="standard", pattern="^(standard|luxury)$")
    fuel_type: str = "Diesel"; transmission: str = "Manual"
    seats: int = Field(ge=17, le=45); daily_rate: float = Field(gt=0)
    security_deposit: float = Field(ge=0); current_odometer: int = Field(default=0, ge=0)
    next_service_odometer: int = Field(default=15000, gt=0); image_url: str
    home_city: str = "Kochi"; permit_document_url: Optional[str] = None
class PickupRequest(BaseModel): pickup_odometer: int = Field(ge=0)
class ReturnRequest(BaseModel):
    return_odometer: int = Field(ge=0)
    damage_estimate: float = Field(default=0, ge=0)
class ServiceResetRequest(BaseModel): next_service_odometer: int = Field(gt=0)
