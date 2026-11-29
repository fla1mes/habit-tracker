from sqlalchemy.orm import Session
from typing import List, Optional
from database.models import Habit

class HabitNotFoundError(Exception):
    """Вызывается, если привычка не найдена или принадлежит другому пользователю"""
    pass

def create_habit(db: Session, user_id: int, title: str, frequency_days: int = 1) -> Habit:
    """Создает новую привычку для пользователя"""
    new_habit = Habit(
        user_id=user_id, 
        title=title, 
        frequency_days=frequency_days
    )
    db.add(new_habit)
    db.commit()
    db.refresh(new_habit)
    return new_habit

def get_user_habits(db: Session, user_id: int, include_archived: bool = False) -> List[Habit]:
    """Возвращает список привычек"""
    query = db.query(Habit).filter(Habit.user_id == user_id)
    
    if not include_archived:
        query = query.filter(Habit.is_archived == False)
        
    return query.order_by(Habit.created_at.desc()).all()

def get_habit_by_id(db: Session, habit_id: int, user_id: int) -> Habit:
    """Возвращает одну привычку, проверяя, что она принадлежит этому пользователю"""
    habit = db.query(Habit).filter(
        Habit.id == habit_id, 
        Habit.user_id == user_id
    ).first()
    
    if not habit:
        raise HabitNotFoundError(f"Привычка с id={habit_id} не найдена.")
    return habit

def update_habit_title(db: Session, habit_id: int, user_id: int, new_title: str) -> Habit:
    """Обновляет название привычки"""
    habit = get_habit_by_id(db, habit_id, user_id) # Проверяем доступ
    habit.title = new_title
    db.commit()
    db.refresh(habit)
    return habit

def archive_habit(db: Session, habit_id: int, user_id: int) -> Habit:
    """Отправляет привычку в архив"""
    habit = get_habit_by_id(db, habit_id, user_id)
    habit.is_archived = True
    db.commit()
    db.refresh(habit)
    return habit

def delete_habit(db: Session, habit_id: int, user_id: int) -> None:
    """Полностью удаляет привычку из БД"""
    habit = get_habit_by_id(db, habit_id, user_id)
    db.delete(habit)
    db.commit()