from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from config import settings, get_day_slots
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
    if not any(service["id"] == booking.service_id for service in services):
        raise HTTPException(status_code=404, detail="Выбрана несуществующая услуга")

    for application in bookings:
        if (application["master_id"] == booking.master_id
            and application["date"] == booking.date
            and application["time"] == booking.time):
            raise HTTPException(status_code=409, detail="Это время уже занято, выберите другое")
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
    return slots