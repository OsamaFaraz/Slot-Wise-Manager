"""Module 8: Appointment Change and Queue Handler"""

import booking
import suggestions
waiting_list = []

def cancel_appointment(appointment_id, appointments, booked_slots):

    if appointment_id not in appointments:
        print("Appointment not found.")
        return

    appointment = appointments[appointment_id]

    if appointment["status"] != "Booked":
        print("Appointment is not booked currently.")
        return

    appointment["status"] = "Cancelled"

    staff_id = appointment["staff_id"]
    start = appointment["start"]

    if staff_id in booked_slots and start in booked_slots[staff_id]:
        booked_slots[staff_id].remove(start)

    print("Appointment cancelled.")

def reschedule(appointment_id, new_time, appointments,
               available_slots, booked_slots, new_date=None):

    if appointment_id not in appointments:
        print("Appointment not found.")
        return

    appointment = appointments[appointment_id]

    if appointment["status"] != "Booked":
        print("Appointment is not booked currently.")
        return

    if new_time not in available_slots:
        print("This time slot is not available.")
        return

    staff_id = appointment["staff_id"]
    if new_date is None:
        new_date = appointment["date"]
    duration = appointment["duration"]

    # Check overlapping appointments
    for other_id, other in appointments.items():
        if other_id == appointment_id:
            continue
        if other["staff_id"] == staff_id and other["date"] == new_date:
            if other["status"] != "Cancelled":
                old_start = other["start"]
                old_end = old_start + other["duration"]
                new_end = new_time + duration
                if new_time < old_end and new_end > old_start:
                    print("This time slot is already booked.")
                    return

    old_time = appointment["start"]

    # Release old slot
    if staff_id in booked_slots and old_time in booked_slots[staff_id]:
        booked_slots[staff_id].remove(old_time)

    # Update appointment
    appointment["start"] = new_time
    appointment["date"] = new_date

    if staff_id not in booked_slots:
        booked_slots[staff_id] = []

    booked_slots[staff_id].append(new_time)

    print("Appointment rescheduled.")


def add_to_waiting_list(customer_id, service, staff_id, date, requested_time):

    customer = {
        "customer_id": customer_id,
        "service": service,
        "staff_id": staff_id,
        "date": date,
        "requested_time": requested_time
    }

    if customer in waiting_list:
        print("You are already on the waiting list for this time.")
        return

    waiting_list.append(customer)
    print("Customer added to waiting list.")


def format_time(time):

    hours = time // 60
    minutes = time % 60
    period = "AM"

    if hours >= 12:
        period = "PM"

    if hours > 12:
        hours -= 12
    elif hours == 0:
        hours = 12

    return f"{hours}:{minutes:02d} {period}"


def view_waiting_list():

    if len(waiting_list) == 0:
        print("Waiting list is empty.")

    else:
        print("\n========== SLOTWISE ==========")
        print("         WAITING LIST")
        print("==============================")

        for customer in waiting_list:
            print("Customer ID:", customer["customer_id"])
            print("Service:", customer["service"])
            print("Staff ID:", customer["staff_id"])
            print("Date:", customer["date"])
            print("Requested Time:", format_time(customer["requested_time"]))
            print("----------------------------")

        print("End of Waiting List.")


def remove_from_waiting_list(customer_id):

    found = False

    for customer in waiting_list:
        if customer["customer_id"] == customer_id:
            waiting_list.remove(customer)
            found = True
            print("Customer removed from waiting list.")
            break

    if not found:
        print("Customer not found in waiting list.")


def fill_from_waiting_list(staff_id, date, all_slots, close_time, services,
                           staff, breaks, holidays, booked_slots,
                           appointments, customers):
    """Call this after a time becomes free. Books every waiting customer
    (first come, first served) whose requested time is now available."""
    for entry in list(waiting_list):   # a copy, because we remove items
        if entry["staff_id"] != staff_id or entry["date"] != date:
            continue
        if entry["service"] not in services:
            continue

        duration = services[entry["service"]]["duration"]
        free_times = suggestions.get_free_starts(
            all_slots, close_time, appointments, breaks, holidays,
            staff_id, date, duration)

        if entry["requested_time"] in free_times:
            print("\nGiving the free time to waiting customer " + entry["customer_id"] + ".")
            appointment_id = booking.book_appointment(
                entry["customer_id"], entry["service"], staff_id, date,
                entry["requested_time"], services, staff, all_slots,
                booked_slots, appointments, customers)
            if appointment_id is not None:
                waiting_list.remove(entry)
