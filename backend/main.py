from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
import datetime as dt
from sqlmodel import Session, select
from src.models.tables import Service, Master, Booking
from src.models.database import get_session
from src.config import settings
from src.schemas.booking import BookingCreate
from src.booking_service import is_free, get_day_slots, get_service_or_error, get_master_or_error, get_busy


app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=[settings.ALLOW_ORIGINS], allow_methods=["*"], allow_headers=["*"])


@app.get("/api/services")
def get_services(session: Session = Depends(get_session)) -> list[Service]:
    return session.exec(select(Service)).all()


@app.get("/api/masters")
def get_masters(session: Session = Depends(get_session)) ->list[Master]:
    return session.exec(select(Master)).all()


@app.post("/api/bookings", status_code=201)
def create_booking(booking: BookingCreate, session: Session = Depends(get_session)) -> Booking:
    if dt.date.today() > booking.date:
        raise HTTPException(status_code=422, detail="Ошибка: запись в прошлом")
    get_master_or_error(session=session, master_id=booking.master_id, lock=True)
    service = get_service_or_error(session=session, service_id=booking.service_id)
    slots = get_day_slots(booking.date, duration_minutes=service.duration_minutes)
    if booking.time not in slots:
        raise HTTPException(status_code=422, detail="Выбрано некорректное время")

    busy = get_busy(session=session, master_id=booking.master_id, date=booking.date)

    if not is_free(busy, booking.date, booking.time, service.duration_minutes):
        raise HTTPException(status_code=409, detail="Это время уже занято, выберите другое")
    new_booking = Booking(**booking.model_dump())
    session.add(new_booking)
    session.commit()
    session.refresh(new_booking)
    return new_booking


@app.get("/api/slots")
def get_slots(date: dt.date, master_id: int, service_id: int, session: Session = Depends(get_session)) -> list[dt.time]:
    get_master_or_error(session=session, master_id=master_id)
    service = get_service_or_error(session=session, service_id=service_id)
    duration = service.duration_minutes
    slots = get_day_slots(date=date, duration_minutes=duration)
    busy = get_busy(session=session, master_id=master_id, date=date)
    return [slot for slot in slots if is_free(busy, date, slot, duration)]