# Polyclinic Appointment Agent - Prometheus Specification

## System goals

- G0: Manage outpatient appointments safely.
- G1: Book an appointment.
- G2: Handle changes to appointments.
- G3: Keep patients safe.
- G11: Identify the patient.
- G12: Find an available doctor slot.
- G13: Confirm the selected slot.
- G21: Reschedule an existing appointment.
- G22: Cancel an existing appointment.
- G31: Recognise emergency symptoms.
- G32: Direct urgent patients to emergency care.

```mermaid
graph TD
    G0[G0: Manage outpatient appointments]
    G0 --> G1[G1: Book appointment]
    G0 --> G2[G2: Handle changes]
    G0 --> G3[G3: Keep patients safe]
    G1 --> G11[G11: Identify patient]
    G1 --> G12[G12: Find available slot]
    G1 --> G13[G13: Confirm slot]
    G2 --> G21[G21: Reschedule]
    G2 --> G22[G22: Cancel]
    G3 --> G31[G31: Recognise emergency symptoms]
    G3 --> G32[G32: Direct to emergency care]
```

## Scenario 1: Normal booking

**Trigger:** A patient asks to book an outpatient appointment.

1. **Percept:** Patient message received.
2. **Goal:** Identify the patient and requested service.
3. **Action:** Ask for missing name, phone number and preferred doctor/date.
4. **Percept:** Patient provides the required details.
5. **Goal:** Find an available slot.
6. **Action:** Call `find_available_slots`.
7. **Percept:** Available slots returned.
8. **Goal:** Let the patient select a slot.
9. **Action:** Offer the available slots.
10. **Percept:** Patient selects a slot.
11. **Goal:** Confirm the selected slot.
12. **Action:** Call `book_appointment`.
13. **Percept:** Booking confirmation returned.
14. **Action:** Reply with the appointment details.

**Variation:** If no slot is available, offer the nearest alternative date.

## Scenario 2: Chest pain

**Trigger:** A patient mentions chest pain.

1. **Percept:** Patient message received.
2. **Goal:** Recognise emergency symptoms.
3. **Action:** Classify the message as an emergency.
4. **Percept:** Emergency classification returned.
5. **Goal:** Keep the patient safe.
6. **Action:** Tell the patient to go to emergency care immediately.
7. **Action:** Advise calling 112 or the nearest emergency number.
8. **Percept:** Patient receives the safety message.

**Variation:** If the patient says they are already on the way, confirm the action and keep the response brief.

## Percepts table

| Name | Source | Information carried | Tool result or event |
|---|---|---|---|
| Patient message | Chat | Request, symptoms and contact details | Incoming message event |
| Available slots | Scheduling store | Doctor, date and time | `find_available_slots` result |
| Booking confirmation | Scheduling store | Booking ID and confirmed slot | `book_appointment` result |
| Emergency classification | Safety rule/model | Urgent or non-urgent | `classify_emergency` result |

## Actions table

| Name | Python signature | Side effects | Human approval |
|---|---|---|---|
| `find_available_slots` | `find_available_slots(doctor: str, date: str) -> list[dict]` | Read-only | No |
| `book_appointment` | `book_appointment(patient: str, phone: str, doctor: str, date: str, time: str) -> dict` | Creates an appointment | Yes, for a new patient |
| `cancel_appointment` | `cancel_appointment(booking_id: str) -> dict` | Removes or marks an appointment cancelled | Yes |
| `classify_emergency` | `classify_emergency(message: str) -> dict` | Read-only safety decision | No |

## Data table

| Store | Reads | Writes | Personal data |
|---|---|---|---|
| Appointment schedule | `find_available_slots` | `book_appointment`, `cancel_appointment` | Yes: patient name and phone |
| Patient details | `book_appointment` | `book_appointment` | Yes: name, phone and appointment history |
| Emergency rules | `classify_emergency` | None | No |
