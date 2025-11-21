from enum import Enum
from pydantic import BaseModel, EmailStr, Field
from datetime import date as dt_date, time as dt_time
from typing import Optional, Dict, Any

class AppointmentType(str, Enum):
    consultation = "consultation"
    followup = "followup"
    physical = "physical"
    specialist = "specialist"

class Patient(BaseModel):
    name: str
    email: EmailStr
    phone: str

class BookingRequest(BaseModel):
    appointment_type: AppointmentType
    date: dt_date = Field(..., description="Date of the appointment (YYYY-MM-DD)")
    start_time: dt_time = Field(..., description="Start time of the appointment", examples=["09:00:00"])
    patient: Patient
    reason: str

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "appointment_type": "consultation",
                    "date": "2024-01-15",
                    "start_time": "09:00:00",
                    "patient": {
                        "name": "John Doe",
                        "email": "john@example.com",
                        "phone": "+1-555-0100"
                    },
                    "reason": "Annual checkup"
                }
            ]
        }
    }

class BookingResponse(BaseModel):
    booking_id: str
    status: str
    confirmation_code: str
    details: Dict[str, Any]

class Slot(BaseModel):
    start_time: dt_time
    end_time: dt_time
    available: bool
