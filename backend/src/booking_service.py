import datetime as dt
from fastapi import HTTPException
from src.data.data import bookings, services, masters
from typing import Any


def is_free(master_id: int, date: dt.date, time: dt.time, duration_minutes: int) -> bool:
    new_start = dt.datetime.combine(date, time)
    new_end = new_start + dt.timedelta(minutes=duration_minutes)
    for item in bookings:
        if item["master_id"] != master_id or item["date"] != date:
            continue
        service = next(s for s in services if s["id"] == item["service_id"])
        busy_start = dt.datetime.combine(item["date"], item["time"])
        busy_end = busy_start + dt.timedelta(minutes=service["duration_minutes"])
        if is_overlap(new_start, new_end, busy_start, busy_end): # Если накладываются => True
            return False
    return True


def get_day_slots(date: dt.date, duration_minutes: int) -> list[dt.time]:
    start = dt.datetime.combine(date, dt.time(10, 0))
    day_end = dt.datetime.combine(date, dt.time(18, 0))
    duration_procedure = dt.timedelta(minutes=duration_minutes)
    slots = []
    while start + duration_procedure <= day_end:
        slots.append(start.time())
        start += dt.timedelta(minutes=30)
    return slots


def is_overlap(new_start, new_end, busy_start, busy_end) -> bool:
    return new_start < busy_end and new_end > busy_start


def get_service_or_error(service_id: int) -> dict[str, Any]:
    service = next((s for s in services if s["id"] == service_id), None)
    if service is None:
        raise HTTPException(status_code=404, detail="Выбрана несуществующая услуга")
    return service


def get_master_or_error(master_id: int) -> dict[str, Any]:
    master = next((master for master in masters if master["id"] == master_id), None)
    if master is None:
        raise HTTPException(status_code=404, detail="Выбран неизвестный мастер")
    return master