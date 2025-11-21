from typing import List, Dict
from datetime import time
from models import BookingResponse

# In-memory storage
appointments: List[dict] = []

# Doctor's schedule (Mock)
doctor_schedule = {
    "work_start": time(9, 0),
    "work_end": time(17, 0),
    "break_start": time(12, 0),
    "break_end": time(13, 0) # Lunch break
}

# Duration in minutes for each appointment type
APPOINTMENT_DURATIONS = {
    "consultation": 30,
    "followup": 15,
    "physical": 45,
    "specialist": 60
}
