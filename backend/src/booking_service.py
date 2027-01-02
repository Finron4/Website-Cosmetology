import datetime as dt
from fastapi import HTTPException
from sqlmodel import Session, select
from src.models.tables import Service, Master, Booking


def is_free(session: Session ,master_id: int, date: dt.date, time: dt.time, duration_minutes: int) -> bool:
    new_start = dt.datetime.combine(date, time)
    new_end = new_start + dt.timedelta(minutes=duration_minutes)
    query = select(Booking).where(Booking.master_id == master_id, Booking.date == date)
    for item in session.exec(query).all():
        service = get_service_or_error(session, item.service_id)
        busy_start = dt.datetime.combine(item.date, item.time)
        busy_end = busy_start + dt.timedelta(minutes=service.duration_minutes)
        if is_overlap(new_start, new_end, busy_start, busy_end): # Если накладываются => True
            return False
    return True


def get_busy():


def get_day_slots(date: dt.date, duration_minutes: int) -> list[dt.time]:
    now = dt.datetime.now()
    start = dt.datetime.combine(date, dt.time(10, 0))
    day_end = dt.datetime.combine(date, dt.time(18, 0))
    duration_procedure = dt.timedelta(minutes=duration_minutes)
    slots = []
    while start + duration_procedure <= day_end:
        if start > now:
            slots.append(start.time())
        start += dt.timedelta(minutes=30)
    return slots


def is_overlap(new_start, new_end, busy_start, busy_end) -> bool:
    return new_start < busy_end and new_end > busy_start


def get_service_or_error(session: Session, service_id: int) -> Service:
    service = session.get(Service, service_id)
    if service is None:
        raise HTTPException(status_code=404, detail="Выбрана несуществующая услуга")
    return service


def get_master_or_error(session: Session, master_id: int) -> Master:
    master = session.get(Master, master_id)
    if master is None:
        raise HTTPException(status_code=404, detail="Выбран неизвестный мастер")
    return master