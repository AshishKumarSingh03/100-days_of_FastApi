"""
Day 003 Solution - Hotel Booking API with Advanced Validation

Features:
- Nested models (Guest, Room, Booking)
- Custom field validators
- Model validators for business logic
- Date validation
- Dynamic pricing calculation
- Promo code validation
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr, field_validator, model_validator
from datetime import datetime, date
from typing import Annotated, Literal
import re


# ============== Models ==============

class Guest(BaseModel):
    """Guest information with validation"""
    email: EmailStr
    phone: str = Field(..., min_length=10)
    name: str = Field(..., min_length=2, max_length=100)
    special_requests: str | None = Field(None, max_length=500)
    
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v: str) -> str:
        # Remove common separators
        cleaned = re.sub(r'[\s\-\(\)]', '', v)
        if not cleaned.isdigit() or len(cleaned) < 10:
            raise ValueError('Phone must contain at least 10 digits')
        return cleaned


class Room(BaseModel):
    """Room details"""
    room_number: int = Field(..., gt=0)
    type: Literal["standard", "deluxe", "suite"]
    price_per_night: float = Field(..., gt=0)
    amenities: list[str] = Field(default_factory=list)


class BookingCreate(BaseModel):
    """Booking creation with complex validation"""
    guest: Guest
    room: Room
    check_in: date
    check_out: date
    promo_code: str | None = Field(None, pattern=r'^[A-Z]{2,10}\d{1,3}$')
    
    @field_validator('check_out')
    @classmethod
    def check_dates(cls, v: date, info) -> date:
        check_in = info.data.get('check_in')
        if check_in and v <= check_in:
            raise ValueError('check_out must be after check_in')
        return v
    
    @model_validator(mode='after')
    def calculate_total_price(self) -> 'BookingCreate':
        # Calculate number of nights
        nights = (self.check_out - self.check_in).days
        
        # Base price
        base_price = self.room.price_per_night * nights
        
        # Weekend surcharge (20% for Fri-Sat)
        weekend_nights = 0
        current_date = self.check_in
        while current_date < self.check_out:
            if current_date.weekday() in [4, 5]:  # Friday=4, Saturday=5
                weekend_nights += 1
            from datetime import timedelta
            current_date += timedelta(days=1)
        
        weekend_surcharge = weekend_nights * self.room.price_per_night * 0.20
        
        # Promo code discount
        discount = 0
        if self.promo_code:
            if self.promo_code.startswith('SAVE'):
                discount_percent = int(self.promo_code[4:])
                discount = (base_price + weekend_surcharge) * (discount_percent / 100)
            elif self.promo_code.startswith('SUMMER'):
                discount = (base_price + weekend_surcharge) * 0.15  # 15% summer discount
        
        # Final total
        self.total_price = round(base_price + weekend_surcharge - discount, 2)
        self.nights = nights
        self.weekend_nights = weekend_nights
        self.discount_applied = round(discount, 2)
        
        return self


class BookingResponse(BookingCreate):
    """Booking response with calculated fields"""
    id: int
    total_price: float
    nights: int
    weekend_nights: int = 0
    discount_applied: float = 0
    created_at: datetime


# ============== Application Setup ==============

app = FastAPI(
    title="Hotel Booking API",
    description="Advanced Pydantic validation example",
    version="0.1.0"
)

# Mock database
bookings_db: list[dict] = []
next_booking_id: int = 1


# ============== Endpoints ==============

@app.post("/bookings/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(booking: BookingCreate):
    """
    Create a hotel booking
    
    Validates:
    - Guest information (email, phone)
    - Room details
    - Date range (check_out > check_in)
    - Calculates total price with weekend rates
    - Applies promo code discounts
    """
    global next_booking_id
    
    booking_data = booking.model_dump()
    booking_data["id"] = next_booking_id
    booking_data["created_at"] = datetime.now()
    
    bookings_db.append(booking_data)
    next_booking_id += 1
    
    return booking_data


@app.get("/bookings/{booking_id}", response_model=BookingResponse)
async def get_booking(booking_id: int):
    """Get booking by ID"""
    for booking in bookings_db:
        if booking["id"] == booking_id:
            return booking
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Booking {booking_id} not found"
    )


@app.get("/bookings/{booking_id}/breakdown")
async def get_price_breakdown(booking_id: int):
    """Get detailed price breakdown for a booking"""
    for booking in bookings_db:
        if booking["id"] == booking_id:
            return {
                "booking_id": booking_id,
                "base_price": booking["room"]["price_per_night"] * booking["nights"],
                "weekend_surcharge": booking.get("weekend_nights", 0) * booking["room"]["price_per_night"] * 0.20,
                "discount": booking.get("discount_applied", 0),
                "total": booking["total_price"],
                "breakdown": {
                    "nights": booking["nights"],
                    "weekend_nights": booking.get("weekend_nights", 0),
                    "promo_code": booking.get("promo_code"),
                    "room_type": booking["room"]["type"]
                }
            }
    
    raise HTTPException(
        status_code=404,
        detail=f"Booking {booking_id} not found"
    )


# ============== Sample Data Helper ==============

def create_sample_booking():
    """Create a sample booking for testing"""
    sample = BookingCreate(
        guest={
            "email": "john@example.com",
            "phone": "555-123-4567",
            "name": "John Doe",
            "special_requests": "Late check-in requested"
        },
        room={
            "room_number": 101,
            "type": "deluxe",
            "price_per_night": 150.0,
            "amenities": ["WiFi", "Breakfast", "Mini-bar"]
        },
        check_in=date.today(),
        check_out=date.fromisoformat(str(date.today().year) + f"-{str(date.today().month).zfill(2)}-{str(date.today().day + 3).zfill(2)}"),
        promo_code="SAVE10"
    )
    return sample


if __name__ == "__main__":
    import uvicorn
    
    print("🏨 Starting Hotel Booking API...")
    print("📖 Docs: http://localhost:8000/docs")
    print("\nTry creating a booking with:")
    print("- Valid email and phone")
    check_in = date.today()
    check_out = date.fromisoformat(str(check_in.year) + f"-{str(check_in.month).zfill(2)}-{str(check_in.day + 3).zfill(2)}")
    print(f"- Check-in: {check_in}, Check-out: {check_out}")
    print("- Promo codes: SAVE10, SAVE20, SUMMER15")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
