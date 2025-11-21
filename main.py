from fastapi import FastAPI, HTTPException, Query
from datetime import date
from typing import List
from models import BookingRequest, BookingResponse, Slot, AppointmentType
from services import get_slots, book_appointment

from fastapi.responses import RedirectResponse

app = FastAPI(title="Medical Clinic Scheduling API")

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

@app.get("/api/calendly/availability", response_model=List[Slot])
def get_availability(
    date: date = Query(..., description="Date to check availability for (YYYY-MM-DD)"),
    appointment_type: AppointmentType = Query(..., description="Type of appointment")
):
    """
    Get available slots for a given date and appointment type.
    """
    return get_slots(date, appointment_type)

@app.post("/api/calendly/book", response_model=BookingResponse)
def create_booking(booking_request: BookingRequest):
    """
    Book an appointment.
    """
    try:
        return book_appointment(booking_request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
