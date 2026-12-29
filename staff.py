""" Module 3: Staff Management """

from auth import ask_name, is_valid_name

def next_staff_id(staff):
    """Make the next free ID: S01, S02, S03 ..."""
    number = 1
    while True:
        staff_id = "S" + str(number).zfill(2)
        if staff_id not in staff:
            return staff_id
        number = number + 1


def add_staff(staff, staff_id, name, service_list):
    """Add one staff member. Returns (True/False, message)."""
    if not is_valid_name(name):
        return (False, "Invalid name. Use letters only (spaces, - and ' are allowed).")
    name = name.strip().title()
    if staff_id in staff:
        return (False, "This staff ID already exists.")
    if len(service_list) == 0:
        return (False, "A staff member needs at least one service.")
    staff[staff_id] = {"name": name, "services": service_list}
    return (True, "Staff added with ID " + staff_id)


def choose_services(services):
    """Show numbered services and let the user pick some.
    Returns a list of service names. Returns an empty list if cancelled."""
    names = list(services.keys())
    if len(names) == 0:
        print("No services exist yet. Add services first.")
        return []
    while True:
        print("Choose services (type numbers separated by commas, e.g. 1,3). Type 0 to cancel.")
        for i in range(len(names)):
            print(str(i + 1) + ". " + names[i])
        answer = input("Your choice: ").strip()
        if answer == "0":
            return []
        parts = answer.split(",")
        chosen = []
        all_valid = True
        for part in parts:
            part = part.strip()
            if part.isdigit() and 1 <= int(part) <= len(names):
                service_name = names[int(part) - 1]
                if service_name not in chosen:
                    chosen.append(service_name)
            else:
                all_valid = False
        if all_valid and len(chosen) > 0:
            return chosen
        print("Invalid choice. Try again.")


def view_staff(staff):
    """Print all staff members."""
    if len(staff) == 0:
        print("No staff registered yet.")
        return
    for staff_id, details in staff.items():
        print(staff_id + " | " + details["name"] + " | " + ", ".join(details["services"]))


def manage_staff(staff, services):
    """Menu to add staff, view staff and change their services.
    Returns the updated staff dictionary."""
    running = True
    while running:
        print("\n--- STAFF MANAGEMENT ---")
        print("1. Add staff member")
        print("2. View staff")
        print("3. Change services of a staff member")
        print("4. Back")
        choice = input("Enter choice (1-4): ").strip()

        if choice == "1":
            name = ask_name("Staff name: ")
            service_list = choose_services(services)
            if len(service_list) == 0:
                print("Staff member was not added.")
            else:
                staff_id = next_staff_id(staff)
                ok, message = add_staff(staff, staff_id, name, service_list)
                print(message)

        elif choice == "2":
            view_staff(staff)

        elif choice == "3":
            staff_id = input("Staff ID (for example S01): ").strip().upper()
            if staff_id in staff:
                new_list = choose_services(services)
                if len(new_list) > 0:
                    staff[staff_id]["services"] = new_list
                    print("Services updated.")
            else:
                print("Staff ID not found.")

        elif choice == "4":
            running = False

        else:
            print("Invalid choice!")
    return staff
