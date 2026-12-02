from database.session import engine, Base
<<<<<<< HEAD
from database import models

def init_db() -> None:
    print("Инициализация базы данных...")
    Base.metadata.create_all(bind = engine)
    print("Готово. Таблицы созданы (или уже существовали).")

=======
from database import models  


def init_db() -> None:
    """Создает все таблицы в БД, если их еще нет."""
    print("Инициализация базы данных...")
    Base.metadata.create_all(bind=engine)
    print("Готово. Таблицы созданы (или уже существовали).")


>>>>>>> feature/database-setup
if __name__ == "__main__":
    init_db()