# Slotwise: Appointment Slot Manager

A console-based appointment booking system in Python for salons, clinics and other small businesses. Built as a Programming Fundamentals lab project at UET Lahore (BS Business Data Analytics).

## Features
- Separate admin and customer panels
- Services, staff, working hours, breaks and holidays
- Booking without overlaps, with nearest free time suggestions
- Cancel, reschedule and an automatic waiting list
- Attendance tracking and daily revenue report
- Data saved in plain text files
- The data folder contains dummy sample data for demonstration only.

## How to run
Requires Python 3. No external libraries.

    python main.py

The `data` folder is created automatically.

## First-time setup
1. Register an admin (the secret code is `ADMIN_CODE` in `auth.py`).
2. Set working hours, then add services and staff.
3. Register a customer and book an appointment.

## Project structure
| File | Purpose |
|---|---|
| `main.py` | Menus and program flow |
| `auth.py` | Registration and login |
| `services.py` | Services, working hours, slots |
| `staff.py` | Staff management |
| `customer.py` | Customer records |
| `availability.py` | Breaks and holidays |
| `booking.py` | Booking appointments |
| `suggestions.py` | Free slot suggestions |
| `changes.py` | Cancel, reschedule, waiting list |
| `schedule.py` | Daily schedule |
| `attendance.py` | Attendance |
| `reports.py` | Daily report |
| `storage.py` | File handling |

## Limitations
This is a learning project: passwords are stored as plain text and the admin code is in the source.
