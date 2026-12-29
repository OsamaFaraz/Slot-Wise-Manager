"""Module 7: Nearest Free Slot Suggester"""

from availability import is_unavailable

def get_free_starts(all_slots, close_time, appointments, breaks, holidays,
                    staff_id, date, duration):
    """Return the start times where a service of this length can be booked
    for this staff member on this date."""
    free = []
    for start in all_slots:
        end = start + duration
        if end <= close_time:
            blocked, reason = is_unavailable(breaks, holidays, staff_id, date, start, duration)
            if not blocked:
                taken = False
                for ap in appointments.values():
                    if ap["staff_id"] == staff_id and ap["date"] == date and ap["status"] != "Cancelled":
                        if start < ap["start"] + ap["duration"] and end > ap["start"]:
                            taken = True
                if not taken:
                    free.append(start)
    return free

def nearest_free_starts(wanted, free_times, count=2):
    """Return up to `count` free start times closest to the wanted time,
    in order of time."""
    pairs = []
    for t in free_times:
        pairs.append((abs(t - wanted), t))
    pairs.sort()
    nearest = []
    for i in range(min(count, len(pairs))):
        nearest.append(pairs[i][1])
    nearest.sort()
    return nearest


def why_not_free(wanted, all_slots, close_time, breaks, holidays,
                 staff_id, date, duration):
    """Return a short reason why this start time cannot be booked."""
    if wanted not in all_slots:
        return "appointments can only start at the times of the working-hour slots."
    if wanted + duration > close_time:
        return "the service would end after closing time."
    blocked, reason = is_unavailable(breaks, holidays, staff_id, date, wanted, duration)
    if blocked:
        return reason
    return "it is already booked."