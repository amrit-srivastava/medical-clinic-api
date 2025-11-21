from datetime import datetime, date, timedelta, time
from typing import List
import uuid
from models import BookingRequest, BookingResponse, Slot, AppointmentType
from db import appointments, doctor_schedule, APPOINTMENT_DURATIONS

def get_slots(query_date: date, appointment_type: AppointmentType) -> List[Slot]:
    duration_minutes = APPOINTMENT_DURATIONS[appointment_type]
    work_start = datetime.combine(query_date, doctor_schedule["work_start"])
    work_end = datetime.combine(query_date, doctor_schedule["work_end"])
    
    # Break times
    break_start = datetime.combine(query_date, doctor_schedule["break_start"]) if "break_start" in doctor_schedule else None
    break_end = datetime.combine(query_date, doctor_schedule["break_end"]) if "break_end" in doctor_schedule else None

    slots = []
    current_time = work_start

    while current_time + timedelta(minutes=duration_minutes) <= work_end:
        slot_end = current_time + timedelta(minutes=duration_minutes)
        
        is_available = True
        
        # Check break overlap
        if break_start and break_end:
            # If slot overlaps with break
            # Overlap logic: (StartA < EndB) and (EndA > StartB)
            if current_time < break_end and slot_end > break_start:
                is_available = False

        # Check existing appointments overlap
        if is_available:
            for appt in appointments:
                appt_date = appt["date"]
                if appt_date != query_date:
                    continue
                
                appt_start = datetime.combine(appt_date, appt["start_time"])
                # Calculate appt_end based on its type
                appt_duration = APPOINTMENT_DURATIONS[appt["appointment_type"]]
                appt_end = appt_start + timedelta(minutes=appt_duration)

                if current_time < appt_end and slot_end > appt_start:
                    is_available = False
                    break
        
        slots.append(Slot(
            start_time=current_time.time(),
            end_time=slot_end.time(),
            available=is_available
        ))
        
        # Increment by duration? Or by a fixed interval (e.g. 15 mins)?
        # Calendly usually offers slots at specific intervals. 
        # The prompt says: "Return available slots". 
        # Usually for a 30 min appt, slots could be 9:00, 9:30, 10:00.
        # Or 9:00, 9:15, 9:30 (overlapping start times).
        # Let's assume slots start every 30 mins for 30 min appts, etc. to keep it simple for now.
        # Actually, let's stick to the duration as the step for simplicity unless specified otherwise.
        # Prompt example: 9:00-9:30, 9:30-10:00. So non-overlapping buckets.
        current_time += timedelta(minutes=duration_minutes)

    return slots

def book_appointment(booking_request: BookingRequest) -> BookingResponse:
    # Validate availability again to prevent race conditions (mock)
    slots = get_slots(booking_request.date, booking_request.appointment_type)
    
    target_slot = None
    for slot in slots:
        if slot.start_time == booking_request.start_time:
            target_slot = slot
            break
    
    if not target_slot:
        raise ValueError(f"Invalid slot time '{booking_request.start_time}'. Slot must match an available start time for the selected appointment type. Please check /availability endpoint for valid slots.")
    
    if not target_slot.available:
        raise ValueError("Slot is not available")

    # Create booking
    booking_id = f"APPT-{booking_request.date.year}-{len(appointments) + 1:03d}"
    confirmation_code = str(uuid.uuid4())[:8].upper()
    
    booking_record = booking_request.dict()
    booking_record["booking_id"] = booking_id
    booking_record["confirmation_code"] = confirmation_code
    booking_record["status"] = "confirmed"
    
    appointments.append(booking_record)
    
    return BookingResponse(
        booking_id=booking_id,
        status="confirmed",
        confirmation_code=confirmation_code,
        details=booking_request.dict()
    )
