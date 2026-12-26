from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from config import settings, get_day_slots, is_overlap
from schemas.booking import BookingCreate
import datetime as dt


app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=[settings.ALLOW_ORIGINS], allow_methods=["*"], allow_headers=["*"])

services = [
    {"id": 1, "name": "Чистка", "price": 700, "duration_minutes": 90, "description": "Чистка лица, тела"},
    {"id": 2, "name": "Эпиляция", "price": 500, "duration_minutes": 60, "description": "Эпиляция волос"},
    {"id": 3, "name": "Инъекционная косметология", "price": 1000, "duration_minutes": 40, "description": "Ботекс"}]

masters = [
    {"id": 1, "name": "Анна", "specialization": "Косметолог"},
    {"id": 2, "name": "Надя", "specialization": "Косметолог"},]

bookings = []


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


@app.get("/api/services")
async def get_services():
    return services

@app.get("/api/masters")
async def get_masters():
    return masters


@app.post("/api/bookings", status_code=201)
async def create_booking(booking: BookingCreate):
    if not any(master["id"] == booking.master_id for master in masters):
        raise HTTPException(status_code=404, detail="Выбран несуществующий мастер")
    service = next((s for s in services if s["id"] == booking.service_id), None)
    if service is None:
        raise HTTPException(status_code=404, detail="Выбрана несуществующая услуга")
    if not is_free(booking.master_id, booking.date, booking.time, service["duration_minutes"]):
        raise HTTPException(status_code=409, detail="Запись занята")

    new_booking = booking.model_dump()
    new_booking["id"] = len(bookings) + 1
    bookings.append(new_booking)
    return new_booking


@app.get("/api/slots")
async def get_slots(date: dt.date, master_id: int, service_id: int) -> list[dt.time]:
    if not any(master["id"] == master_id for master in masters):
        raise HTTPException(status_code=404, detail="Выбран несуществующий мастер")
    service = next((s for s in services if s["id"] == service_id), None)
    if service is None:
        raise HTTPException(status_code=404, detail="Выбрана несуществующая услуга")
    duration = service["duration_minutes"]
    slots = get_day_slots(date=date, duration_minutes=duration)
    return [slot for slot in slots if is_free(master_id, date, slot, duration)]