
"""Module 6: Smart Appointment Scheduler"""
def generate_appointment_id(appointments):
    number = 1
    while True:
        appointment_id = "A" + str(number).zfill(2)
        if appointment_id not in appointments:
            return appointment_id

        number += 1


def book_appointment(customer_id, service, staff_id, date, start,services, staff, available_slots, booked_slots,
                     appointments, customers):
    service = service.strip().title()

    # Check customer
    if customer_id not in customers:
        print("Customer not found.")
        return None

    # Check service
    if service not in services:
        print("Service not available.")
        return None

    # Check staff
    if staff_id not in staff:
        print("Staff not available.")
        return None

    # Check whether staff provides this service
    if service not in staff[staff_id]["services"]:
        print("This staff member does not provide this service.")
        return None

    # Check available time
    if start not in available_slots:
        print("Time slot is not available.")
        return None

    duration = services[service]["duration"]

    # Check overlapping appointments for the same staff and date
    for ap in appointments.values():
        if ap["staff_id"] == staff_id and ap["date"] == date:
            if ap["status"] != "Cancelled":
                existing_start = ap["start"]
                existing_end = existing_start + ap["duration"]

                new_end = start + duration

                if start < existing_end and new_end > existing_start:
                    print("This time slot is already booked.")
                    return None

    # Generate unique appointment ID
    appointment_id = generate_appointment_id(appointments)

    # Store appointment
    appointments[appointment_id] = {
        "customer_id": customer_id,
        "service": service,
        "staff_id": staff_id,
        "date": date,
        "start": start,
        "duration": duration,
        "status": "Booked"
    }

    # Update customer's appointment history
    customers[customer_id]["appointment_history"].append(appointment_id)

    # Update booked slots
    if staff_id not in booked_slots:
        booked_slots[staff_id] = []

    booked_slots[staff_id].append(start)

    print("Appointment booked successfully.")
    print("Appointment ID:", appointment_id)

    return appointment_id