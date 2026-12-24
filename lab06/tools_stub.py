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


def classify_emergency(message: str) -> dict:
    """Return a fake emergency classification."""
    urgent_words = ("chest pain", "difficulty breathing", "severe bleeding")
    return {
        "urgent": any(word in message.lower() for word in urgent_words),
        "reason": "Matched an emergency symptom" if any(
            word in message.lower() for word in urgent_words
        ) else "No emergency symptom matched",
    }
