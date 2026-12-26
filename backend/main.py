from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import datetime as dt
from src.config import settings
from src.schemas.booking import BookingCreate
from src.data.data import bookings, services, masters
from src.booking_service import is_free, get_day_slots, get_service_or_error


app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=[settings.ALLOW_ORIGINS], allow_methods=["*"], allow_headers=["*"])


@app.get("/api/services")
async def get_services():
    return services


@app.get("/api/masters")
async def get_masters():
    return masters


@app.post("/api/bookings", status_code=201)
async def create_booking(booking: BookingCreate):
    if dt.date.today() > booking.date:
        raise HTTPException(status_code=422, detail="Ошибка: запись в прошлом")

    if not any(master["id"] == booking.master_id for master in masters):
        raise HTTPException(status_code=404, detail="Выбран несуществующий мастер")
    service = get_service_or_error(service_id=booking.service_id)
    slots = get_day_slots(booking.date, duration_minutes=service["duration_minutes"])

    if booking.time not in slots:
        raise HTTPException(status_code=422, detail="Выбрано некорректное время")
    if not is_free(booking.master_id, booking.date, booking.time, service["duration_minutes"]):
        raise HTTPException(status_code=409, detail="Это время уже занято, выберите другое")

    new_booking = booking.model_dump()
    new_booking["id"] = len(bookings) + 1
    bookings.append(new_booking)
    return new_booking


@app.get("/api/slots")
async def get_slots(date: dt.date, master_id: int, service_id: int) -> list[dt.time]:
    if not any(master["id"] == master_id for master in masters):
        raise HTTPException(status_code=404, detail="Выбран несуществующий мастер")
    service = get_service_or_error(service_id=service_id)
    duration = service["duration_minutes"]
    slots = get_day_slots(date=date, duration_minutes=duration)
    return [slot for slot in slots if is_free(master_id, date, slot, duration)]