# Medical Clinic Scheduling API

This project implements a backend API for a medical clinic scheduling system. It simulates Calendly-like functionality for fetching availability and booking appointments.

## 1. Setup Instructions

### Prerequisites
- Python 3.10+
- pip

### Installation
1. Clone the repository.
2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Environment Variables
This project uses an in-memory mock database, so no external database connection strings are required.
- No specific environment variables are needed for the default configuration.

### Running the Application
Start the FastAPI server using uvicorn:
```bash
uvicorn main:app --reload
```
The API will be available at `http://127.0.0.1:8000`.
Interactive API docs are available at `http://127.0.0.1:8000/docs`.

## 2. System Design

### Architecture
The project follows a clean separation of concerns:
- **`main.py`**: API Layer - Defines the FastAPI endpoints and handles HTTP requests/responses.
- **`services.py`**: Business Logic Layer - Contains the core scheduling logic (slot generation, conflict detection).
- **`models.py`**: Data Layer - Pydantic models for request/response validation and type definitions.
- **`db.py`**: Storage Layer - In-memory mock database and configuration (doctor schedule, appointment durations).

### Tool Calling Strategy
This API is designed to be consumed by an AI agent or a frontend client. The "tools" available are:

1.  **Check Availability** (`GET /api/calendly/availability`)
    -   **Purpose**: Finds available time slots for a specific date and appointment type.
    -   **Inputs**: `date` (YYYY-MM-DD), `appointment_type` (e.g., 'consultation').
    -   **Output**: List of slots with start/end times and availability status.

2.  **Book Appointment** (`POST /api/calendly/book`)
    -   **Purpose**: Books a specific slot if available.
    -   **Inputs**: `date`, `start_time`, `appointment_type`, `patient` details.
    -   **Output**: Confirmation details including a unique booking ID.

## 3. Scheduling Logic

### How Available Slots are Determined
Slots are generated dynamically based on the doctor's daily schedule defined in `db.py`:
-   **Work Hours**: 09:00 to 17:00.
-   **Break Time**: 12:00 to 13:00 (Lunch).
-   **Logic**: The system iterates from the start of the work day, creating slots of the required duration.

### Appointment Type Handling
Different appointment types have different durations, which affects slot generation:
-   `consultation`: 30 minutes
-   `followup`: 15 minutes
-   `physical`: 45 minutes
-   `specialist`: 60 minutes

### Conflict Prevention
The system ensures no double-booking by performing two checks:
1.  **Break Overlap**: Slots that overlap with the doctor's break time (12:00-13:00) are marked as unavailable.
2.  **Existing Appointments**: The system checks against the in-memory `appointments` list. If a requested slot overlaps with an existing booking, it is marked as unavailable.
    -   *Overlap Condition*: `(RequestStart < ExistingEnd) and (RequestEnd > ExistingStart)`

## 4. Testing

### Running Tests
A standalone test script is provided to verify the API functionality.
```bash
python test_api.py
```

### Test Coverage
The `test_api.py` script covers the following scenarios:

1.  **Availability Check**:
    -   Verifies that slots are generated correctly (e.g., 9:00-9:30 for a consultation).
    -   Verifies that break times (12:00) are marked as unavailable.

2.  **Booking Flow**:
    -   Successfully books an available slot (e.g., 10:00).
    -   Verifies that the booked slot becomes unavailable in subsequent availability checks.

3.  **Edge Cases & Error Handling**:
    -   **Double Booking**: Attempts to book a slot that has already been confirmed. Expects a `400 Bad Request` with a "Slot is not available" error.
    -   **Invalid Inputs**: Pydantic validation ensures correct data types for dates and times.


