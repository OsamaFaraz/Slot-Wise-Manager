"""Module 4: Customer Registration and History"""

def generate_customer_id(customers):
    number = 1

    while True:
        customer_id = "C" + str(number).zfill(2)

        if customer_id not in customers:
            return customer_id

        number += 1


def register_customer(customers, name, phone):
    name = name.strip().title()
    phone = phone.strip()

    if name == "":
        print("Customer name cannot be empty.")
        return None

    if phone == "":
        print("Phone number cannot be empty.")
        return None

    # Check whether customer already exists
    for customer_id, details in customers.items():
        if details["phone"] == phone:
            print("Customer already registered.")
            print("Customer ID:", customer_id)
            return customer_id

    customer_id = generate_customer_id(customers)

    customers[customer_id] = {
        "name": name,
        "phone": phone,
        "total_visits": 0,
        "missed_appointments": 0,
        "appointment_history": [],
        "attendance_history" : []
    }

    print("Customer registered successfully.")
    print("Customer ID:", customer_id)

    return customer_id


def find_customer(phone, customers):
    phone = phone.strip()

    for customer_id, details in customers.items():
        if details["phone"] == phone:
            return customer_id

    return None

def view_customer_history(customer_id, customers):
    if customer_id not in customers:
        print("Customer not found.")
        return

    customer = customers[customer_id]

    print("\n========== CUSTOMER HISTORY ==========")
    print("Customer ID:", customer_id)
    print("Name:", customer["name"])
    print("Phone:", customer["phone"])
    print("Total Visits:", customer["total_visits"])
    print("Missed Appointments:", customer["missed_appointments"])

    print("\nAppointment History:")

    if len(customer["appointment_history"]) == 0:
        print("No appointment history available.")
    else:
        for appointment_id in customer["appointment_history"]:
            print(appointment_id)

    print("======================================")
