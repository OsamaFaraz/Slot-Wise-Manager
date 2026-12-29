"""Module 10: Customer Attendance Tracker"""

def mark_attendance(appointment_id, status, appointments,
                    customers, booked_slots):

    if appointment_id not in appointments:
        print("Appointment not found.")
        return

    if status not in ["Completed", "Missed"]:
        print("Invalid attendance status.")
        return

    appointment = appointments[appointment_id]

    if appointment["status"] != "Booked":
        print("Appointment is not currently booked.")
        return

    customer_id = appointment["customer_id"]

    if customer_id not in customers:
        print("Customer not found.")
        return

    # Update appointment status
    appointment["status"] = status

    customer = customers[customer_id]

    record = {
        "appointment_id": appointment_id,
        "status": status
    }

    customer["attendance_history"].append(record)

    if status == "Completed":
        customer["total_visits"] += 1
        print("Appointment marked as completed.")

    elif status == "Missed":
        customer["missed_appointments"] += 1
        print("Appointment marked as missed.")

    # Release the booked slot
    staff_id = appointment["staff_id"]
    start = appointment["start"]

    if staff_id in booked_slots and start in booked_slots[staff_id]:
        booked_slots[staff_id].remove(start)


def view_attendance(customer_id, customers):

    if customer_id not in customers:
        print("Customer not found.")
        return

    customer = customers[customer_id]

    print("\n========== ATTENDANCE RECORD ==========")
    print("Customer:", customer["name"])
    print("Customer ID:", customer_id)
    print("Total Visits:", customer["total_visits"])
    print("Missed Appointments:", customer["missed_appointments"])

    print("\nAttendance History:")

    if len(customer["attendance_history"]) == 0:
        print("No attendance records available.")

    else:
        for record in customer["attendance_history"]:
            print("Appointment ID:", record["appointment_id"])
            print("Status:", record["status"])
            print("----------------------------")
    print("=======================================")
