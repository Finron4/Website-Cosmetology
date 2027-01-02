from sqlmodel import SQLModel, Field
import datetime as dt


class Service(SQLModel, table=True):
    id: int | None= Field(default=None, primary_key=True)
    name: str
    price: int
    duration_minutes: int
    description: str


class Master(SQLModel, table=True):
    id: int | None= Field(default=None, primary_key=True)
    name: str
    specialization: str


class Booking(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    client_name: str
    client_phone: str
    service_id: int = Field(foreign_key='service.id')
    master_id: int = Field(foreign_key='master.id')
    date: dt.date
    time: dt.time


class Account(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    login: str = Field(unique=True)
    password_hash: str
    master_id: int = Field(foreign_key='master.id')