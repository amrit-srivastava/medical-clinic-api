from fastapi.testclient import TestClient
from main import app
from datetime import date, time
import json

client = TestClient(app)

def test_availability():
    print("Testing Availability...")
    response = client.get("/api/calendly/availability?date=2024-01-15&appointment_type=consultation")
    assert response.status_code == 200
    slots = response.json()
    print(f"Found {len(slots)} slots")
    # Verify structure
    assert "start_time" in slots[0]
    assert "end_time" in slots[0]
    assert "available" in slots[0]
    
    # Verify logic: 9:00 start, 30 min duration
    assert slots[0]["start_time"] == "09:00:00"
    assert slots[0]["end_time"] == "09:30:00"
    
    # Verify break time (12:00-13:00) is not available or not present depending on logic
    # My logic marks them as unavailable if they overlap
    # Let's check 12:00 slot
    for slot in slots:
        if slot["start_time"] == "12:00:00":
            print(f"Slot 12:00 availability: {slot['available']}")
            assert slot["available"] == False

def test_booking():
    print("\nTesting Booking...")
    booking_data = {
        "appointment_type": "consultation",
        "date": "2024-01-15",
        "start_time": "10:00:00",
        "patient": {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1-555-0100"
        },
        "reason": "Annual checkup"
    }
    
    response = client.post("/api/calendly/book", json=booking_data)
    if response.status_code != 200:
        print(response.json())
    assert response.status_code == 200
    data = response.json()
    print(f"Booking confirmed: {data['booking_id']}")
    assert data["status"] == "confirmed"

    # Verify slot is now unavailable
    print("Verifying slot is now unavailable...")
    response = client.get("/api/calendly/availability?date=2024-01-15&appointment_type=consultation")
    slots = response.json()
    for slot in slots:
        if slot["start_time"] == "10:00:00":
            print(f"Slot 10:00 availability: {slot['available']}")
            assert slot["available"] == False

def test_overlap_booking():
    print("\nTesting Overlap Booking...")
    # Try to book the same slot again
    booking_data = {
        "appointment_type": "consultation",
        "date": "2024-01-15",
        "start_time": "10:00:00",
        "patient": {
            "name": "Jane Doe",
            "email": "jane@example.com",
            "phone": "+1-555-0101"
        },
        "reason": "Another checkup"
    }
    
    response = client.post("/api/calendly/book", json=booking_data)
    print(f"Overlap booking status: {response.status_code}")
    assert response.status_code == 400
    assert "Slot is not available" in response.json()["detail"]

if __name__ == "__main__":
    try:
        test_availability()
        test_booking()
        test_overlap_booking()
        print("\nAll tests passed!")
    except AssertionError as e:
        print(f"\nTest failed: {e}")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
