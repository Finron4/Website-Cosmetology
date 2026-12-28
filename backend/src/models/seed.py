from sqlmodel import Session, select
from src.data.data import services, masters
from src.models.database import engine, create_tables
from src.models.tables import Service, Master


def add_services():
    with Session(engine) as session:
        if session.exec(select(Service)).first():
            return
        for service in services:
            session.add(Service(**service))
        session.commit()


def show_services():
    with Session(engine) as session:
        for service in session.exec(select(Service)).all():
            print(service.id, service.name, service.price)


def add_masters():
    with Session(engine) as session:
        if session.exec(select(Master)).first():
            return
        for master in masters:
            session.add(Master(**master))
        session.commit()


def show_masters():
    with Session(engine) as session:
        for master in session.exec(select(Master)).all():
            print(master.id, master.name, master.specialization)


if __name__ == "__main__":
    create_tables()
    add_services()
    add_masters()
    show_services()