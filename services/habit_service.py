from sqlalchemy.orm import Session
from typing import List, Optional
from database.models import Habit, HabitLog
from datetime import date, timedelta, datetime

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


def mark_habit_completed(db: Session, habit_id: int, user_id: int, target_date: date = None) -> HabitLog:
    """
    Отмечает привычку выполненной на определенную дату (по умолчанию сегодня)
    Если она уже отмечена на эту дату, ничего не делает (защита от дублей)
    """
    if target_date is None:
        target_date = date.today()

    # Проверяем, что привычка принадлежит пользователю
    habit = get_habit_by_id(db, habit_id, user_id)

    # Ищем, нет ли уже отметки на эту дату
    existing_log = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.completed_date == target_date
    ).first()

    if existing_log:
        return existing_log # Уже выполнено

    # Создаем новую запись
    new_log = HabitLog(habit_id=habit_id, completed_date=target_date)
    db.add(new_log)
    db.commit()
    db.refresh(new_log)
    return new_log


def unmark_habit_completed(db: Session, habit_id: int, user_id: int, target_date: date = None) -> None:
    """Отменяет выполнение привычки на определенную дату"""
    if target_date is None:
        target_date = date.today()
        
    get_habit_by_id(db, habit_id, user_id) # Проверка доступа

    log = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id,
        HabitLog.completed_date == target_date
    ).first()

    if log:
        db.delete(log)
        db.commit()


def calculate_streak(db: Session, habit_id: int) -> int:
    """
    Считает текущую серию (сколько дней подряд привычка выполнялась)
    Например, если отмечено 1, 2, 3 ноября, а сегодня 3 ноября — серия 3
    """
    # Получаем все отметки по убыванию даты
    logs = db.query(HabitLog).filter(
        HabitLog.habit_id == habit_id
    ).order_by(HabitLog.completed_date.desc()).all()

    if not logs:
        return 0

    streak = 0
    # Ожидаемая дата: начинаем с сегодня или с последней отметки, если она была вчера
    today = date.today()
    check_date = today
    
    # Если последняя отметка была не сегодня и не вчера, серия прервалась
    if logs[0].completed_date < today - timedelta(days=1):
        return 0

    # Идем по логам и ищем непрерывную цепочку
    logged_dates = {log.completed_date for log in logs} # Множество для быстрого поиска
    
    while check_date in logged_dates:
        streak += 1
        check_date -= timedelta(days=1)

    return streak

def clear_archive(db: Session, user_id: int, days_old: int = None) -> int:
    """
    Удаляет привычки из архива
    :param days_old: Если указано, удаляет только те, что были архивированы более N дней назад
                     Если None, удаляет весь архив
    :return: Количество удаленных привычек
    """
    query = db.query(Habit).filter(
        Habit.user_id == user_id,
        Habit.is_archived == True
    )

    # Примечание: в нашей модели нет поля "дата архивации". 
    # Для простоты используем created_at, но в идеале нужно добавить поле archived_at.
    if days_old is not None:
        cutoff_date = datetime.now() - timedelta(days=days_old)
        query = query.filter(Habit.created_at < cutoff_date)

    habits_to_delete = query.all()
    count = len(habits_to_delete)

    for habit in habits_to_delete:
        db.delete(habit) # Каскадное удаление удалит и логи (благодаря ondelete="CASCADE")
    
    db.commit()
    return count

def unarchive_habit(db: Session, habit_id: int, user_id: int) -> Habit:
    """Возвращает привычку из архива в активные"""
    habit = get_habit_by_id(db, habit_id, user_id)
    
    if not habit.is_archived:
        return habit # Она и так активна, ничего не делаем
        
    habit.is_archived = False
    db.commit()
    db.refresh(habit)
    return habit