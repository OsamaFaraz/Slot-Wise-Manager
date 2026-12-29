"""Module 12: File Storage"""

import os
BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FOLDER = os.path.join(BASE_FOLDER, "data")


def get_file_path(filename):
    return os.path.join(DATA_FOLDER, filename)



def read_lines(filename):
    """Read a data file. Returns a list of lines. Empty list if the file does not exist."""
    os.makedirs(DATA_FOLDER, exist_ok=True)
    path = get_file_path(filename)
    if not os.path.exists(path):
        return []
    lines = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line != "":
                lines.append(line)
    return lines


def write_lines(filename, lines):
    """Replace the whole file with these lines."""
    os.makedirs(DATA_FOLDER, exist_ok=True)
    with open(get_file_path(filename), "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")

def save_users(users):
    """One line per account: username|password|role|name|customer_id"""
    lines = []
    for username, u in users.items():
        customer_id = u["customer_id"]
        if customer_id is None:
            customer_id = "-"
        line = "|".join([username, u["password"], u["role"], u["name"], customer_id])
        lines.append(line)
    write_lines("users.txt", lines)


def load_users():
    """Read users.txt and return the users dictionary."""
    users = {}
    for line in read_lines("users.txt"):
        parts = line.split("|")
        if len(parts) == 5:
            username = parts[0]
            customer_id = parts[4]
            if customer_id == "-":
                customer_id = None
            users[username] = {
                "username": username,
                "password": parts[1],
                "role": parts[2],
                "name": parts[3],
                "customer_id": customer_id
            }
    return users

def save_customers(customers):
    """One line per customer:
    ID|name|phone|visits|missed|appointment ids|attendance records"""
    lines = []
    for customer_id, c in customers.items():
        history = ",".join(c["appointment_history"])
        records = []
        for r in c["attendance_history"]:
            records.append(r["appointment_id"] + ":" + r["status"])
        attendance = ",".join(records)
        line = "|".join([customer_id, c["name"], c["phone"],
                         str(c["total_visits"]), str(c["missed_appointments"]),
                         history, attendance])
        lines.append(line)
    write_lines("customers.txt", lines)


def load_customers():
    """Read customers.txt and return the customers dictionary."""
    customers = {}
    for line in read_lines("customers.txt"):
        parts = line.split("|")
        if len(parts) == 7 and parts[3].isdigit() and parts[4].isdigit():
            history = []
            if parts[5] != "":
                history = parts[5].split(",")
            attendance = []
            if parts[6] != "":
                for item in parts[6].split(","):
                    pair = item.split(":")
                    if len(pair) == 2:
                        attendance.append({"appointment_id": pair[0], "status": pair[1]})
            customers[parts[0]] = {
                "name": parts[1],
                "phone": parts[2],
                "total_visits": int(parts[3]),
                "missed_appointments": int(parts[4]),
                "appointment_history": history,
                "attendance_history": attendance
            }
    return customers


def save_settings(settings):
    """One line: open_time|close_time|slot_length (all in minutes)"""
    line = "|".join([str(settings["open_time"]),
                     str(settings["close_time"]),
                     str(settings["slot_length"])])
    write_lines("settings.txt", [line])


def load_settings():
    """Return the saved working hours as a dictionary, or None if there are none."""
    lines = read_lines("settings.txt")
    if len(lines) == 0:
        return None
    parts = lines[0].split("|")
    if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit() and parts[2].isdigit():
        return {"open_time": int(parts[0]),
                "close_time": int(parts[1]),
                "slot_length": int(parts[2])}
    return None

def save_services(services):
    """One line per service: name|duration|price"""
    lines = []
    for name, d in services.items():
        lines.append("|".join([name, str(d["duration"]), str(d["price"])]))
    write_lines("services.txt", lines)


def load_services():
    """Read services.txt and return the services dictionary."""
    services = {}
    for line in read_lines("services.txt"):
        parts = line.split("|")
        if len(parts) == 3 and parts[1].isdigit() and parts[2].isdigit():
            services[parts[0]] = {"duration": int(parts[1]), "price": int(parts[2])}
    return services

def save_staff(staff):
    """One line per staff member: ID|name|service1,service2"""
    lines = []
    for staff_id, d in staff.items():
        lines.append("|".join([staff_id, d["name"], ",".join(d["services"])]))
    write_lines("staff.txt", lines)


def load_staff():
    """Read staff.txt and return the staff dictionary."""
    staff = {}
    for line in read_lines("staff.txt"):
        parts = line.split("|")
        if len(parts) == 3 and parts[2] != "":
            staff[parts[0]] = {"name": parts[1], "services": parts[2].split(",")}
    return staff

def save_breaks(breaks):
    """One line per break: staff_id|start|end  (staff_id can be ALL)"""
    lines = []
    for b in breaks:
        lines.append("|".join([b["staff_id"], str(b["start"]), str(b["end"])]))
    write_lines("breaks.txt", lines)


def load_breaks():
    """Read breaks.txt and return the list of breaks."""
    breaks = []
    for line in read_lines("breaks.txt"):
        parts = line.split("|")
        if len(parts) == 3 and parts[1].isdigit() and parts[2].isdigit():
            breaks.append({"staff_id": parts[0],
                           "start": int(parts[1]),
                           "end": int(parts[2])})
    return breaks

def save_holidays(holidays):
    """One date per line."""
    write_lines("holidays.txt", holidays)


def load_holidays():
    """Read holidays.txt and return the list of dates."""
    return read_lines("holidays.txt")

def save_appointments(appointments):
    """One line per appointment:
    ID|customer_id|service|staff_id|date|start|duration|status"""
    lines = []
    for appointment_id, ap in appointments.items():
        line = "|".join([appointment_id, ap["customer_id"], ap["service"],
                         ap["staff_id"], ap["date"], str(ap["start"]),
                         str(ap["duration"]), ap["status"]])
        lines.append(line)
    write_lines("appointments.txt", lines)


def load_appointments():
    """Read appointments.txt and return the appointments dictionary."""
    appointments = {}
    for line in read_lines("appointments.txt"):
        parts = line.split("|")
        if len(parts) == 8 and parts[5].isdigit() and parts[6].isdigit():
            appointments[parts[0]] = {
                "customer_id": parts[1],
                "service": parts[2],
                "staff_id": parts[3],
                "date": parts[4],
                "start": int(parts[5]),
                "duration": int(parts[6]),
                "status": parts[7]
            }
    return appointments


def save_waiting_list(waiting_list):
    """One line per request: customer_id|service|staff_id|date|time"""
    lines = []
    for w in waiting_list:
        lines.append("|".join([w["customer_id"], w["service"], w["staff_id"],
                               w["date"], str(w["requested_time"])]))
    write_lines("waiting_list.txt", lines)


def load_waiting_list():
    """Read waiting_list.txt and return the waiting list."""
    waiting_list = []
    for line in read_lines("waiting_list.txt"):
        parts = line.split("|")
        if len(parts) == 5 and parts[4].isdigit():
            waiting_list.append({"customer_id": parts[0],
                                 "service": parts[1],
                                 "staff_id": parts[2],
                                 "date": parts[3],
                                 "requested_time": int(parts[4])})
    return waiting_list 