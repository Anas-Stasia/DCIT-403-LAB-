from tools_stub import book_appointment, find_available_slots


def run_scenario() -> None:
    print("1. Percept: patient asks to book an appointment")
    print("2. Goal: identify patient and requested service")
    print("3. Action: ask for patient, phone, doctor and date")
    patient = "Ama Mensah"
    phone = "0200000000"
    doctor = "Dr. Nkrumah"
    date = "2026-12-30"

    print("4. Percept: patient details received")
    print("5. Goal: find an available slot")
    slots = find_available_slots(doctor, date)
    print(f"6. Action: find_available_slots -> {slots}")

    print("7. Percept: available slot returned")
    print("8. Goal: confirm selected slot")
    selected = slots[0]
    confirmation = book_appointment(
        patient,
        phone,
        selected["doctor"],
        selected["date"],
        selected["time"],
    )
    print(f"9. Action: book_appointment -> {confirmation}")
    print("10. Percept: confirmation received")
    print("11. Action: reply with appointment details")


if __name__ == "__main__":
    run_scenario()
