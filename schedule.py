"""Module 9: Daily Schedule Viewer"""

from services import minutes_to_text


def display_schedule(appointments, all_slots, staff, breaks,
                     customers=None, holidays=None, date=None, slot_length=30):
    """Print the day's schedule for every staff member.
    The first four arguments are the team's agreed ones.
    The last four are optional extras (they have default values)."""
    if customers is None:
        customers = {}
    if holidays is None:
        holidays = []

    if date is not None and date in holidays:
        print("The business is closed on " + date + " (holiday).")
        return
    if len(staff) == 0:
        print("No staff registered yet.")
        return
    if len(all_slots) == 0:
        print("No slots yet. Set the working hours first.")
        return

    if date is not None:
        print("\nSCHEDULE FOR " + date)

    for staff_id, details in staff.items():
        print("\n=== " + details["name"] + " (" + staff_id + ") ===")
        for slot in all_slots:
            slot_end = slot + slot_length
            line = "FREE"

            # Step 1: is this slot inside a break?
            for b in breaks:
                if b["staff_id"] == "ALL" or b["staff_id"] == staff_id:
                    if slot < b["end"] and slot_end > b["start"]:
                        line = "BREAK"

            # Step 2: is this slot inside an appointment?
            for appointment_id, ap in appointments.items():
                if ap["staff_id"] == staff_id and ap["status"] != "Cancelled":
                    same_day = True
                    if date is not None and "date" in ap and ap["date"] != date:
                        same_day = False
                    if same_day and ap["start"] <= slot < ap["start"] + ap["duration"]:
                        if slot == ap["start"]:
                            customer_id = ap["customer_id"]
                            if customer_id in customers:
                                customer_name = customers[customer_id]["name"]
                            else:
                                customer_name = customer_id
                            line = ap["service"] + " - " + customer_name
                            line = line + " [" + ap["status"] + "]"
                        else:
                            line = "(continued)"

            print(minutes_to_text(slot) + "  " + line)
