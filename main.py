"""Slotwise Main program"""

import datetime
import attendance
import auth
import availability
import booking
import changes
import customer
import reports
import schedule
import services
import storage
import staff
import suggestions


# Shared dictionaries
settings_data = {"open_time": None, "close_time": None, "slot_length": 30}
users_data = {}
services_data = {}
staff_data = {}
customers_data = {}
appointments = {}

# Shared lists
breaks_data = []
holidays_data = []
booked_slots = {}



def get_slots():
    """Return the list of time slots (empty if the working hours are not set yet)."""
    if settings_data["open_time"] is None:
        return []
    return services.generate_slots(settings_data["open_time"],
                                   settings_data["close_time"],
                                   settings_data["slot_length"])


def admin_working_hours():
    """Show, set or change the working hours."""
    print("\n--- WORKING HOURS ---")
    if settings_data["open_time"] is None:
        print("Working hours are not set yet.")
    else:
        opens = services.minutes_to_text(settings_data["open_time"])
        closes = services.minutes_to_text(settings_data["close_time"])
        print("Current hours: " + opens + " to " + closes +
              ", slot length " + str(settings_data["slot_length"]) + " minutes.")
        answer = input("Do you want to change them? (y/n): ").strip().lower()
        if answer != "y":
            return

    open_time, close_time, slot_length = services.set_working_hours()

    has_upcoming = False
    for ap in appointments.values():
        if ap["status"] == "Booked" and is_upcoming(ap["date"], ap["start"]):
            has_upcoming = True

    if has_upcoming and slot_length != settings_data["slot_length"]:
        print("The slot length cannot be changed while upcoming appointments exist.")
        return

    for name, details in services_data.items():
        if details["duration"] % slot_length != 0:
            print("Slot length " + str(slot_length) + " does not fit the service " + name +
                  " (" + str(details["duration"]) + " minutes). Edit that service first.")
            return

    settings_data["open_time"] = open_time
    settings_data["close_time"] = close_time
    settings_data["slot_length"] = slot_length
    storage.save_settings(settings_data)
    print("Working hours saved.")

def admin_services():
    """Add, edit and view services. Needs the working hours first."""
    if settings_data["open_time"] is None:
        print("Please set the working hours first (option 1).")
        return
    services.setup_services(services_data, settings_data["slot_length"])
    storage.save_services(services_data)
    print("Services saved.")

def admin_staff():
    """Add staff, view staff, change their services. Needs services first."""
    if len(services_data) == 0:
        print("Please add services first (option 2).")
        return
    staff.manage_staff(staff_data, services_data)
    storage.save_staff(staff_data)
    print("Staff saved.")


def admin_breaks():
    """Breaks and holidays."""
    availability.breaks_menu(breaks_data, holidays_data, staff_data)
    storage.save_breaks(breaks_data)
    storage.save_holidays(holidays_data)
    print("Breaks and holidays saved.")


def ask_any_date():
    """Ask for any valid date (past dates allowed). Enter means today."""
    today = datetime.date.today().isoformat()
    while True:
        text = input("Date (YYYY-MM-DD), press Enter for today: ").strip()
        if text == "":
            return today
        if availability.is_valid_date(text):
            return text
        print("Invalid date.")


def admin_schedule():
    date = ask_any_date()
    schedule.display_schedule(appointments, get_slots(), staff_data, breaks_data,
                              customers_data, holidays_data, date,
                              settings_data["slot_length"])


def admin_appointments():
    """Cancel or reschedule any customer's upcoming appointment."""
    print("\n1. Cancel\n2. Reschedule\n3. Back")
    choice = input("Enter choice (1-3): ").strip()
    if choice == "1":
        customer_cancel(None)      # None means: all customers
    elif choice == "2":
        customer_reschedule(None)


def admin_attendance():
    """Mark past appointments as Completed or Missed."""
    pending = []
    for appointment_id, ap in appointments.items():
        if ap["status"] == "Booked" and not is_upcoming(ap["date"], ap["start"]):
            pending.append(appointment_id)
    if len(pending) == 0:
        print("No appointments are waiting for attendance.")
        return
    print("")
    for i in range(len(pending)):
        ap = appointments[pending[i]]
        print(str(i + 1) + ". " + pending[i] + " | " + ap["date"] + " | " +
              services.minutes_to_text(ap["start"]) + " | " + ap["service"] +
              " | " + ap["customer_id"])
    number = choose_number(len(pending), "Appointment number")
    if number == 0:
        return
    answer = input("1. Completed  2. Missed: ").strip()
    if answer == "1":
        status = "Completed"
    elif answer == "2":
        status = "Missed"
    else:
        print("Invalid choice!")
        return
    attendance.mark_attendance(pending[number - 1], status, appointments,
                               customers_data, booked_slots)
    save_booking_data()


def admin_waiting_list():
    changes.view_waiting_list()
    if len(changes.waiting_list) == 0:
        return
    customer_id = input("Customer ID to remove (Enter to go back): ").strip().upper()
    if customer_id != "":
        changes.remove_from_waiting_list(customer_id)
        storage.save_waiting_list(changes.waiting_list)


def admin_customers():
    if len(customers_data) == 0:
        print("No customers registered yet.")
        return
    print("")
    for customer_id, c in customers_data.items():
        print(customer_id + " | " + c["name"] + " | " + c["phone"])
    customer_id = input("Customer ID for details (Enter to go back): ").strip().upper()
    if customer_id != "":
        customer.view_customer_history(customer_id, customers_data)
        if customer_id in customers_data:
            attendance.view_attendance(customer_id, customers_data)


def admin_report():
    date = ask_any_date()
    reports.daily_report(date, appointments, services_data)

def admin_panel(user):
    running = True
    while running:
        print("\n========== ADMIN PANEL ==========")
        print("Welcome, " + user["name"] + "!")
        print("1. Working hours")
        print("2. Services")
        print("3. Staff")
        print("4. Breaks & holidays")
        print("5. Daily schedule")
        print("6. Appointments (cancel / reschedule)")
        print("7. Attendance")
        print("8. Waiting list")
        print("9. Customers")
        print("10. Daily report")
        print("11. Logout")
        choice = input("Enter choice (1-11): ").strip()

        if choice == "1":
            admin_working_hours()

        elif choice == "2":
            admin_services()

        elif choice == "3":
            admin_staff()

        elif choice == "4":
            admin_breaks()

        elif choice == "5":
            admin_schedule()

        elif choice == "6":
            admin_appointments()

        elif choice == "7":
            admin_attendance()

        elif choice == "8":
            admin_waiting_list()

        elif choice == "9":
            admin_customers()

        elif choice == "10":
            admin_report()
        elif choice == "11":
            print("Logged out.")
            running = False

        else:
            print("Invalid choice!")

def choose_number(count, question):
    """Ask for a number from 1 to count. Returns it, or 0 to cancel."""
    while True:
        text = input(question + " (0 to cancel): ").strip()
        if text.isdigit() and 0 <= int(text) <= count:
            return int(text)
        print("Please enter a number from 0 to " + str(count) + ".")


def ask_date():
    """Keep asking for a date (YYYY-MM-DD) that is valid and not in the past."""
    today = datetime.date.today().isoformat()
    while True:
        text = input("Date (YYYY-MM-DD), today is " + today + ": ").strip()
        if not availability.is_valid_date(text):
            print("Invalid date. Use YYYY-MM-DD, for example " + today + ".")
        elif text < today:
            print("That date is in the past.")
        else:
            return text

def is_upcoming(date, start):
    """True if this date and time are still in the future."""
    now = datetime.datetime.now()
    today = now.date().isoformat()
    if date != today:
        return date > today
    return start > now.hour * 60 + now.minute


def get_free_times(staff_id, date, duration, booked):
    """Free start times that have not passed yet.
    'booked' is the appointments dictionary to check against."""
    free = suggestions.get_free_starts(
        get_slots(), settings_data["close_time"], booked,
        breaks_data, holidays_data, staff_id, date, duration)
    upcoming = []
    for start in free:
        if is_upcoming(date, start):
            upcoming.append(start)
    return upcoming


def choose_service_and_staff():
    """Returns (service_name, staff_id), or (None, None) if cancelled."""
    if settings_data["open_time"] is None or len(services_data) == 0 or len(staff_data) == 0:
        print("Sorry, the business is not ready for bookings yet.")
        return None, None

    service_names = list(services_data.keys())
    print("\nChoose a service:")
    for i in range(len(service_names)):
        name = service_names[i]
        d = services_data[name]
        print(str(i + 1) + ". " + name + " (" + str(d["duration"]) + " min, price " + str(d["price"]) + ")")
    number = choose_number(len(service_names), "Service number")
    if number == 0:
        return None, None
    service_name = service_names[number - 1]

    staff_ids = []
    for staff_id, details in staff_data.items():
        if service_name in details["services"]:
            staff_ids.append(staff_id)
    if len(staff_ids) == 0:
        print("No staff member provides this service yet.")
        return None, None
    print("\nChoose a staff member:")
    for i in range(len(staff_ids)):
        print(str(i + 1) + ". " + staff_data[staff_ids[i]]["name"])
    number = choose_number(len(staff_ids), "Staff number")
    if number == 0:
        return None, None
    return service_name, staff_ids[number - 1]


def pick_time(staff_id, date, duration, free_times):
    """Ask for a time. If it is not free, offer the nearest ones.
    Returns the chosen start time, or None if cancelled."""
    wanted = services.ask_time("\nWhich time do you want? (HH:MM): ")
    if wanted in free_times:
        return wanted
    if not is_upcoming(date, wanted):
        reason = "that time has already passed."
    else:
        reason = suggestions.why_not_free(
            wanted, get_slots(), settings_data["close_time"], breaks_data,
            holidays_data, staff_id, date, duration)
    print("Sorry, " + services.minutes_to_text(wanted) + " is not available: " + reason)
    nearest = suggestions.nearest_free_starts(wanted, free_times)
    print("\nNearest available times:")
    for i in range(len(nearest)):
        print(str(i + 1) + ". " + services.minutes_to_text(nearest[i]))
    number = choose_number(len(nearest), "Time number")
    if number == 0:
        return None
    return nearest[number - 1]


def save_booking_data():
    """Save everything that a booking, cancellation or reschedule can change."""
    storage.save_appointments(appointments)
    storage.save_customers(customers_data)
    storage.save_waiting_list(changes.waiting_list)


def fill_free_time(staff_id, date):
    changes.fill_from_waiting_list(
        staff_id, date, get_slots(), settings_data["close_time"],
        services_data, staff_data, breaks_data, holidays_data,
        booked_slots, appointments, customers_data)


def customer_book(user):
    """Book an appointment step by step."""
    service_name, staff_id = choose_service_and_staff()
    if service_name is None:
        return
    duration = services_data[service_name]["duration"]
    appointment_date = ask_date()

    free_times = get_free_times(staff_id, appointment_date, duration, appointments)
    if appointment_date in holidays_data:
        print("Holiday. Book an appointment for another date.")
        return
    if len(free_times) == 0:
        print("No free times on this date. You can book for any other date/time or join the waiting list.")
        return
    start = pick_time(staff_id, appointment_date, duration, free_times)
    if start is None:
        return

    print("\n--- PLEASE CHECK ---")
    print("Service: " + service_name + " (price " + str(services_data[service_name]["price"]) + ")")
    print("With: " + staff_data[staff_id]["name"])
    print("Date: " + appointment_date)
    print("Time: " + services.minutes_to_text(start) + " to " + services.minutes_to_text(start + duration))
    answer = input("Confirm the booking? (y/n): ").strip().lower()
    if answer == "y":
        booking.book_appointment(
            user["customer_id"], service_name, staff_id, appointment_date, start,
            services_data, staff_data, get_slots(), booked_slots,
            appointments, customers_data)
        save_booking_data()
    else:
        print("Booking cancelled.")


def customer_my_appointments(user):
    """Show all appointments of the logged-in customer."""
    mine = []
    for appointment_id, ap in appointments.items():
        if ap["customer_id"] == user["customer_id"]:
            mine.append((ap["date"], ap["start"], appointment_id))
    if len(mine) == 0:
        print("You have no appointments yet.")
        return
    mine.sort()
    print("\n--- MY APPOINTMENTS ---")
    for item in mine:
        ap = appointments[item[2]]
        if ap["staff_id"] in staff_data:
            staff_name = staff_data[ap["staff_id"]]["name"]
        else:
            staff_name = ap["staff_id"]
        print(item[2] + " | " + ap["date"] + " | " + services.minutes_to_text(ap["start"]) +
              " | " + ap["service"] + " with " + staff_name + " | " + ap["status"])


def choose_my_appointment(user, question):
    """Show upcoming bookings and let the user pick one.
    user=None means all customers (for the admin).
    Returns the appointment ID, or None."""
    mine = []
    for appointment_id, ap in appointments.items():
        if ((user is None or ap["customer_id"] == user["customer_id"])
                and ap["status"] == "Booked" and is_upcoming(ap["date"], ap["start"])):
            mine.append(appointment_id)
    if len(mine) == 0:
        print("You have no upcoming appointments." if user else "There are no upcoming appointments.")
        return None
    print("")
    for i in range(len(mine)):
        ap = appointments[mine[i]]
        print(str(i + 1) + ". " + mine[i] + " | " + ap["date"] + " | " +
              services.minutes_to_text(ap["start"]) + " | " + ap["service"] +
              " | " + ap["customer_id"])
    number = choose_number(len(mine), question)
    if number == 0:
        return None
    return mine[number - 1]


def customer_cancel(user):
    appointment_id = choose_my_appointment(user, "Which one to cancel")
    if appointment_id is None:
        return
    answer = input("Are you sure? (y/n): ").strip().lower()
    if answer != "y":
        print("Nothing was cancelled.")
        return
    changes.cancel_appointment(appointment_id, appointments, booked_slots)
    ap = appointments[appointment_id]
    fill_free_time(ap["staff_id"], ap["date"])
    save_booking_data()


def customer_reschedule(user):
    appointment_id = choose_my_appointment(user, "Which one to reschedule")
    if appointment_id is None:
        return
    ap = appointments[appointment_id]
    staff_id = ap["staff_id"]
    old_date = ap["date"]
    old_start = ap["start"]
    if staff_id not in staff_data:
        print("This staff member is no longer available. Please cancel and book again.")
        return

    new_date = ask_date()

    # leave out this appointment, so it does not block its own new time
    others = dict(appointments)
    del others[appointment_id]
    free_times = get_free_times(staff_id, new_date, ap["duration"], others)
    if len(free_times) == 0:
        print("No free times on " + new_date + ".")
        return

    new_start = pick_time(staff_id, new_date, ap["duration"], free_times)
    if new_start is None:
        return
    if new_date == old_date and new_start == old_start:
        print("That is already your appointment time.")
        return

    changes.reschedule(appointment_id, new_start, appointments,
                       get_slots(), booked_slots, new_date)
    fill_free_time(staff_id, old_date)
    save_booking_data()


def customer_join_waiting_list(user):
    service_name, staff_id = choose_service_and_staff()
    if service_name is None:
        return
    duration = services_data[service_name]["duration"]
    date = ask_date()
    wanted = services.ask_time("Which time are you waiting for? (HH:MM): ")

    # {} means "ignore bookings": is this a working time at all?
    if wanted not in get_free_times(staff_id, date, duration, {}):
        print("That time cannot be booked (past, holiday, break or outside working hours).")
        return
    if wanted in get_free_times(staff_id, date, duration, appointments):
        print("That time is free now. Please book it with option 3.")
        return

    for ap in appointments.values():
        if (ap["customer_id"] == user["customer_id"] and ap["status"] == "Booked"
                and ap["staff_id"] == staff_id and ap["date"] == date
                and wanted < ap["start"] + ap["duration"]
                and wanted + duration > ap["start"]):
            print("You already have a booking at this time.")
            return

    changes.add_to_waiting_list(user["customer_id"], service_name, staff_id, date, wanted)
    storage.save_waiting_list(changes.waiting_list)


def customer_panel(user):
    running = True
    while running:
        print("\n========== CUSTOMER PANEL ==========")
        print("Welcome, " + user["name"] + "!")
        print("1. View services")
        print("2. View staff")
        print("3. Book an appointment")
        print("4. My appointments")
        print("5. Cancel an appointment")
        print("6. Reschedule an appointment")
        print("7. Join the waiting list")
        print("8. My attendance record")
        print("9. Logout")
        choice = input("Enter choice (1-9): ").strip()

        if choice == "1":
            services.view_services(services_data)
        elif choice == "2":
            staff.view_staff(staff_data)
        elif choice == "3":
            customer_book(user)
        elif choice == "4":
            customer_my_appointments(user)
        elif choice == "5":
            customer_cancel(user)
        elif choice == "6":
            customer_reschedule(user)
        elif choice == "7":
            customer_join_waiting_list(user)
        elif choice == "8":
            attendance.view_attendance(user["customer_id"], customers_data)
        elif choice == "9":
            print("Logged out.")
            running = False
        else:
            print("Invalid choice!")        

def ask_role():
    """Ask who the user is. Returns "admin", "customer" or None."""
    print("\nWho are you?")
    print("1. Admin (business owner / manager)")
    print("2. Customer")
    print("3. Back")
    choice = input("Enter choice (1-3): ").strip()
    if choice == "1":
        return "admin"
    elif choice == "2":
        return "customer"
    elif choice == "3":
        return None
    else:
        print("Invalid choice!")
        return None


def welcome_menu():
    running = True
    while running:
        print("\n========== WELCOME TO SLOTWISE ==========")
        print("1. Login")
        print("2. Register")
        print("3. Exit")
        choice = input("Enter choice (1-3): ").strip()

        if choice == "1":
            role = ask_role()
            if role is not None:
                user = auth.login_user(users_data, role)
                if user is not None:
                    if role == "admin":
                        admin_panel(user)
                    else:
                        customer_panel(user)
        elif choice == "2":
            role = ask_role()
            created = False
            if role == "admin":
                created = auth.register_admin(users_data)
            elif role == "customer":
                created = auth.register_customer_account(users_data, customers_data)
            if created:
                storage.save_users(users_data)
                storage.save_customers(customers_data)
            
        elif choice == "3":
            print("Thank you for using SlotWise!")
            running = False

        else:
            print("Invalid choice!")
        

def load_saved_data():
    """Read the saved files into the shared dictionaries."""
    users_data.update(storage.load_users())
    customers_data.update(storage.load_customers())
    appointments.update(storage.load_appointments())
    changes.waiting_list.extend(storage.load_waiting_list())
    services_data.update(storage.load_services())
    staff_data.update(storage.load_staff())
    breaks_data.extend(storage.load_breaks())
    holidays_data.extend(storage.load_holidays())
    saved_hours = storage.load_settings()
    if saved_hours is not None:
        settings_data.update(saved_hours)


if __name__ == "__main__":
    load_saved_data()
    welcome_menu()