"""Module 5: Break & Holiday Management"""


from services import minutes_to_text, ask_time


def is_valid_date(date_text):
    """Check that text looks like a real date: YYYY-MM-DD."""
    parts = date_text.split("-")
    if len(parts) != 3:
        return False
    year_text = parts[0]
    month_text = parts[1]
    day_text = parts[2]
    if not (year_text.isdigit() and month_text.isdigit() and day_text.isdigit()):
        return False
    if len(year_text) != 4 or len(month_text) != 2 or len(day_text) != 2:
        return False
    year = int(year_text)
    month = int(month_text)
    day = int(day_text)
    if month < 1 or month > 12:
        return False
    days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
        days_in_month[1] = 29
    if day < 1 or day > days_in_month[month - 1]:
        return False
    return True


def manage_breaks(breaks, staff_id, start, end):
    """Add one break. Returns (True/False, message)."""

    if start >= end:
        return (False, "Break must end after it starts.")

    for b in breaks:
        if b["staff_id"] == "ALL" or staff_id == "ALL" or b["staff_id"] == staff_id:
            if start < b["end"] and end > b["start"]:
                return (False, "This break overlaps an existing break.")

    breaks.append({
        "staff_id": staff_id,
        "start": start,
        "end": end
    })

    return (True, "Break added.")


def add_holiday(holidays, date):
    """Add one closed date. Returns (True/False, message)."""
    date = date.strip()
    if not is_valid_date(date):
        return (False, "Invalid date. Use YYYY-MM-DD, for example 2026-12-25.")
    if date in holidays:
        return (False, "This holiday is already added.")
    holidays.append(date)
    return (True, "Holiday added.")


def is_unavailable(breaks, holidays, staff_id, date, start, duration):
    """Check if a staff member cannot work at this date and time.
    Returns (True, reason) if blocked, or (False, "") if free."""
    if date in holidays:
        return (True, "Holiday. Book appointment for any other date.")
    end = start + duration
    for b in breaks:
        if b["staff_id"] == "ALL" or b["staff_id"] == staff_id:
            if start < b["end"] and end > b["start"]:
                return (True, "Break time.")
    return (False, "")


def view_breaks_and_holidays(breaks, holidays):
    """Print all breaks and holidays."""
    print("\nBreaks:")
    if len(breaks) == 0:
        print("  none")
    for i in range(len(breaks)):
        b = breaks[i]
        break_text = minutes_to_text(b["start"]) + " to " + minutes_to_text(b["end"])
        print("  " + str(i + 1) + ". " + b["staff_id"] + " | " + break_text)
    print("Holidays:")
    if len(holidays) == 0:
        print("  none")
    for date in holidays:
        print("  " + date)


def breaks_menu(breaks, holidays, staff):
    """Menu for Module 5. Changes the breaks and holidays lists."""
    running = True
    while running:
        print("\n--- BREAKS & HOLIDAYS ---")
        print("1. Add a break")
        print("2. Add a holiday")
        print("3. View breaks and holidays")
        print("4. Remove a break")
        print("5. Back")
        choice = input("Enter choice (1-5): ").strip()

        if choice == "1":
            staff_id = input("Staff ID (or ALL for the whole business): ").strip().upper()
            if staff_id != "ALL" and staff_id not in staff:
                print("Staff ID not found.")
            else:
                start = ask_time("Break start (HH:MM): ")
                end = ask_time("Break end (HH:MM): ")
                ok, message = manage_breaks(breaks, staff_id, start, end)
                print(message)

        elif choice == "2":
            date = input("Holiday date (YYYY-MM-DD): ")
            ok, message = add_holiday(holidays, date)
            print(message)

        elif choice == "3":
            view_breaks_and_holidays(breaks, holidays)

        elif choice == "4":
            view_breaks_and_holidays(breaks, holidays)
            number = input("Break number to remove: ").strip()
            if number.isdigit() and 1 <= int(number) <= len(breaks):
                breaks.pop(int(number) - 1)
                print("Break removed.")
            else:
                print("Invalid number.")

        elif choice == "5":
            running = False

        else:
            print("Invalid choice!")
