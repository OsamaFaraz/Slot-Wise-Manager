"""Module 1: Service & Working Hours Setup"""
"""Module 2: Slot Generator"""


def text_to_minutes(text):
    """Change text like '09:30' into minutes from midnight (570).
    Return None if the text is not a valid time."""
    text = text.strip()
    parts = text.split(":")
    if len(parts) != 2:
        return None
    hour_text = parts[0]
    minute_text = parts[1]
    if not hour_text.isdigit() or not minute_text.isdigit():
        return None
    hour = int(hour_text)
    minute = int(minute_text)
    if hour > 23 or minute > 59:
        return None
    return hour * 60 + minute


def minutes_to_text(minutes):
    """Change minutes from midnight (570) into text like '09:30'."""
    hour = minutes // 60
    minute = minutes % 60
    return str(hour).zfill(2) + ":" + str(minute).zfill(2)


def ask_time(message):
    """Keep asking until the user types a valid time like 09:30."""
    while True:
        text = input(message)
        minutes = text_to_minutes(text)
        if minutes is not None:
            return minutes
        print("Invalid time. Please type it like 09:30 (24-hour format).")


def ask_whole_number(message, minimum):
    """Keep asking until the user types a whole number >= minimum."""
    while True:
        text = input(message).strip()
        if text.isdigit() and int(text) >= minimum:
            return int(text)
        print("Please enter a whole number of at least " + str(minimum) + ".")


def ask_duration(slot_length):
    """Ask for a service duration that fits exactly into slots."""
    while True:
        duration = ask_whole_number("Duration in minutes: ", 1)
        if duration % slot_length == 0:
            return duration
        print("Duration must be a multiple of " + str(slot_length) + " minutes.")


def view_services(services):
    """Print all services in a small table."""
    if len(services) == 0:
        print("No services added yet.")
        return
    print("")
    print("Service".ljust(18) + "Minutes".ljust(10) + "Price")
    for name, details in services.items():
        print(name.ljust(18) + str(details["duration"]).ljust(10) + str(details["price"]))


def setup_services(services, slot_length=30):
    """Menu to add / edit / view services. Returns the updated services dictionary."""
    running = True
    while running:
        print("\n--- SERVICES ---")
        print("1. Add a service")
        print("2. Edit a service")
        print("3. View services")
        print("4. Back")
        choice = input("Enter choice (1-4): ").strip()

        if choice == "1":
            name = input("Service name: ").strip().title()
            if name == "":
                print("Name cannot be empty.")
            elif "|" in name or "," in name:
                print("The characters | and , are not allowed.")
            elif name in services:
                print("This service already exists. Use Edit instead.")
            else:
                duration = ask_duration(slot_length)
                price = ask_whole_number("Price: ", 0)
                services[name] = {"duration": duration, "price": price}
                print("Service added.")

        elif choice == "2":
            name = input("Which service do you want to edit? ").strip().title()
            if name in services:
                duration = ask_duration(slot_length)
                price = ask_whole_number("New price: ", 0)
                services[name]["duration"] = duration
                services[name]["price"] = price
                print("Service updated.")
            else:
                print("Service not found.")

        elif choice == "3":
            view_services(services)

        elif choice == "4":
            running = False

        else:
            print("Invalid choice!")
    return services


def set_working_hours():
    """Ask for opening time, closing time and slot length.
    Returns three numbers: (open_time, close_time, slot_length) in minutes."""
    open_time = ask_time("Opening time (HH:MM): ")
    close_time = ask_time("Closing time (HH:MM): ")
    while close_time <= open_time:
        print("Closing time must be after opening time.")
        close_time = ask_time("Closing time (HH:MM): ")

    slot_length = ask_whole_number("Slot length in minutes (for example 30): ", 5)
    while slot_length > close_time - open_time:
        print("Slot length is longer than the whole working day.")
        slot_length = ask_whole_number("Slot length in minutes (for example 30): ", 5)

    return open_time, close_time, slot_length


def generate_slots(open_time, close_time, slot_length):
    """Return a list of slot start times, for example [540, 570, 600, ...]."""
    slots = []
    t = open_time
    while t + slot_length <= close_time:
        slots.append(t)
        t = t + slot_length
    return slots
