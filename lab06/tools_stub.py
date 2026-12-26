"""Fictional tool stubs for the polyclinic appointment specification."""


def find_available_slots(doctor: str, date: str) -> list[dict]:
    """Return fake available slots for a doctor and date."""
    return [{"doctor": doctor, "date": date, "time": "10:00"}]


def book_appointment(
    patient: str,
    phone: str,
    doctor: str,
    date: str,
    time: str,
) -> dict:
    """Create a fake appointment and return a confirmation."""
    return {
        "status": "confirmed",
        "booking_id": "APPT-001",
        "patient": patient,
        "phone": phone,
        "doctor": doctor,
        "date": date,
        "time": time,
    }


def cancel_appointment(booking_id: str) -> dict:
    """Cancel a fake appointment."""
    return {"status": "cancelled", "booking_id": booking_id}


def find_appointment(patient: str, phone: str) -> dict:
    """Look up a patient's booking so it can be changed or cancelled (fake data)."""
    return {"booking_id": "APPT-001", "patient": patient, "phone": phone}


def reschedule_appointment(booking_id: str, date: str, time: str) -> dict:
    """Move an existing appointment to a new date and time (fake data)."""
    return {"status": "rescheduled", "booking_id": booking_id, "date": date, "time": time}


def classify_emergency(message: str) -> dict:
    """Flag possible emergencies by phrase. A keyword list cannot catch every wording."""
    urgent_words = (
        "chest pain", "pain in my chest", "chest hurts", "difficulty breathing",
        "cannot breathe", "can't breathe", "severe bleeding", "bleeding heavily",
        "fainted", "unconscious", "seizure",
    )
    text = message.lower().replace("\u2019", "'")
    urgent = any(word in text for word in urgent_words)
    return {
        "urgent": urgent,
        "reason": "Matched an emergency symptom" if urgent else "No emergency symptom matched",
    }
