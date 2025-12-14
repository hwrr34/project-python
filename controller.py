# controller.py
from model import Actor, SessionLocal

def get_actors():
    session = SessionLocal()
    try:
        return session.query(Actor).all()
    finally:
        session.close()

def create_actor(name: str):
    session = SessionLocal()
    try:
        actor = Actor(name=name)
        session.add(actor)
        session.commit()
        session.refresh(actor)
        return actor
    finally:
        session.close()
