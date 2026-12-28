from pydantic import BaseModel, Field
import datetime as dt
from src.config import settings


class BookingCreate(BaseModel):
    client_name: str = Field(min_length=settings.MIN_LENGTH, max_length=settings.MAX_LENGTH)
    client_phone: str = Field(min_length=settings.MIN_PHONE_LENGTH, max_length=settings.MAX_PHONE_LENGTH)
    service_id: int
    master_id: int
    date: dt.date
    time: dt.time
