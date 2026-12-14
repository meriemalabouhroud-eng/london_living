from datetime import date, timedelta


def monthly_occupancy(periods, total_rooms, year):
    """periods: list of (room_id, start_date, end_date) of confirmed bookings."""
    rates = []
    for month in range(1, 13):
        first = date(year, month, 1)
        next_month = date(year + month // 12, month % 12 + 1, 1)
        last = next_month - timedelta(days=1)
        rooms = {room for room, start, end in periods if start <= last and end >= first}
        rates.append(round(len(rooms) * 100 / total_rooms, 1) if total_rooms else 0)
    return rates