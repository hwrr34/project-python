# model.py
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

# Database config
DB_USER = "root"
DB_PASSWORD = root1234

DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "actor_db"

# Use pymysql driver
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# SQLAlchemy setup
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Actor table
class Actor(Base):
    __tablename__ = "actors"
    id = Column(Integer, primary_key=True)
    name = Column(String(100))
    last_name = Column(String(100))
    age = Column(Integer)
    film_count = Column(Integer)

# Initialize database
def init_db():
    Base.metadata.create_all(bind=engine)
