from dataclasses import dataclass
import datetime as dt

@dataclass(frozen=True)
class Settings:
    MIN_LENGTH: int = 4
    MAX_LENGTH: int = 20
    MAX_PHONE_LENGTH: int = 12
    ALLOW_ORIGINS = "http://localhost:5500"

settings = Settings()


def get_day_slots(date: dt.date, duration_minutes: int) -> list[dt.time]:
    start = dt.datetime.combine(date, dt.time(10, 0))
    day_end = dt.datetime.combine(date, dt.time(18, 0))
    duration_procedure = dt.timedelta(minutes=duration_minutes)
    slots = []

    while start + duration_procedure <= day_end:
        slots.append(start.time())
        start += dt.timedelta(minutes=30)
    return slots

def is_overlap(start1, end1, start2, end2) -> bool:
    return