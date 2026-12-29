"""Module 11: Daily Report and Revenue"""

def daily_report(report_date, appointments, services):
    total_appointments = 0
    booked_count = 0
    completed_count = 0
    cancelled_count = 0
    missed_count = 0
    total_revenue = 0

    for appointments_id, details in appointments.items():
        if details["date"] == report_date:
            total_appointments += 1

            if details["status"] == "Booked":
                booked_count += 1

            elif details["status"] == "Completed":
                completed_count += 1

                if details["service"] in services:
                    total_revenue += services[details["service"]]["price"]

            elif details["status"] == "Cancelled":
                cancelled_count += 1

            elif details["status"] == "Missed":
                missed_count += 1

    print("\n========== DAILY REPORT ==========")
    print("Daily Report for:", report_date)
    print("Total Appointments:", total_appointments)
    print("Booked:", booked_count)
    print("Completed:", completed_count)
    print("Cancelled:", cancelled_count)
    print("Missed:", missed_count)
    print("Total Revenue:", total_revenue)
    print("==================================")
