import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

if os.getenv("FLET_APP_STORAGE_DATA"):
    # На мобильных устройствах используем системную папку для данных
    DB_PATH = os.path.join(os.getenv("FLET_APP_STORAGE_DATA"), "habit_tracker.db")
else:
    # На компьютере (Windows/Linux/Mac) создаем файл в корне проекта
    DB_PATH = "habit_tracker.db"
DataBaseURL = f"sqlite:///{DB_PATH}"
engine = create_engine(DataBaseURL, echo=False)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit = False)

Base = declarative_base()