from sqlalchemy.orm import Session
from database.models import User
from services.security import get_password_hash, verify_password


class UserAlreadyExistsError(Exception):
    """Вызывается, если логин уже занят."""
    pass


class InvalidCredentialsError(Exception):
    """Вызывается, если логин или пароль неверные."""
    pass

class InvalidPasswordError(Exception):
    """Вызывается, если текущий пароль введен неверно."""
    pass


def register_user(db: Session, username: str, password: str) -> User:
    """
    Регистрирует нового пользователя.
    
    :param db: Сессия SQLAlchemy
    :param username: Логин
    :param password: Чистый пароль
    :return: Объект User
    :raises UserAlreadyExistsError: если такой логин уже есть
    """
    # 1. Проверяем, нет ли уже такого пользователя
    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise UserAlreadyExistsError(f"Пользователь с логином '{username}' уже существует.")

    # 2. Хешируем пароль
    hashed_pwd = get_password_hash(password)

    # 3. Создаем и сохраняем пользователя
    new_user = User(username=username, password_hash=hashed_pwd)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # Обновляем объект, чтобы получить id из БД

    return new_user


def authenticate_user(db: Session, username: str, password: str) -> User:
    """
    Проверяет логин и пароль.
    
    :param db: Сессия SQLAlchemy
    :param username: Логин
    :param password: Чистый пароль
    :return: Объект User, если пароль верный
    :raises InvalidCredentialsError: если логин не найден или пароль неверный
    """
    # 1. Ищем пользователя по логину
    user = db.query(User).filter(User.username == username).first()
    
    # 2. Если пользователя нет — ошибка
    if not user:
        raise InvalidCredentialsError("Неверный логин или пароль.")

    # 3. Проверяем пароль
    if not verify_password(password, user.password_hash):
        raise InvalidCredentialsError("Неверный логин или пароль.")

    
    return user

def change_password(db: Session, user_id: int, current_password: str, new_password: str) -> bool:
    """
    Меняет пароль пользователя
    
    :param db: Сессия SQLAlchemy
    :param user_id: ID пользователя, который меняет пароль
    :param current_password: Текущий пароль (для проверки)
    :param new_password: Новый пароль
    :return: True, если пароль успешно изменен
    :raises InvalidPasswordError: если текущий пароль неверный
    :raises ValueError: если новый пароль слишком короткий или пустой
    """
    # 1. Валидация нового пароля (базовая)
    if not new_password or len(new_password) < 6:
        raise ValueError("Новый пароль должен содержать минимум 6 символов.")

    # 2. Находим пользователя
    from database.models import User
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError("Пользователь не найден.")

    # 3. Проверяем текущий пароль
    if not verify_password(current_password, user.password_hash):
        raise InvalidPasswordError("Текущий пароль введен неверно.")

    # 4. Хешируем и сохраняем новый пароль
    user.password_hash = get_password_hash(new_password)
    db.commit()
    
    return True

def update_clear_period(db: Session, user_id: int, days: int) -> User:
    """
    Обновляет период хранения архива для пользователя
    :param days: 7, 30, 90 или 0 (если 0 означает "Никогда")
    """
    from database.models import User
    
    # Валидация
    if days < 0:
        raise ValueError("Период очистки не может быть отрицательным")
        
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise ValueError("Пользователь не найден")

    user.clear_period = days
    db.commit()
    db.refresh(user)
    return user