from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

services = [
    {"id": 1, "name": "Чистка", "price": 700, "duration_minutes": 90, "description": "Чистка лица, тела"},
    {"id": 2, "name": "Эпиляция", "price": 500, "duration_minutes": 60, "description": "Эпиляция волос"},
    {"id": 3, "name": "Инъекционная косметология", "price": 1000, "duration_minutes": 40, "description": "Ботекс"}]

masters = [
    {"id": 1, "name": "Анна", "specialization": "Косметолог"},
    {"id": 2, "name": "Надя", "specialization": "Косметолог"},
]

@app.get("/api/services")
async def get_services():
    return services

@app.get("/api/masters")
async def get_masters():
    return masters

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500"],
    allow_methods=["*"],
    allow_headers=["*"])