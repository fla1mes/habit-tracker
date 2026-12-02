from datetime import date, timedelta
from database.session import SessionLocal
from services.auth_service import register_user, UserAlreadyExistsError
from services.habit_service import (
    create_habit, mark_habit_completed, unmark_habit_completed, 
    calculate_streak, archive_habit, clear_archive, get_user_habits
)
from database.models import User

def run_tracking_test():
    db = SessionLocal()

    # Подготовка пользователя
    try:
        user = register_user(db, "tracker_test", "pass")
    except UserAlreadyExistsError:
        user = db.query(User).filter(User.username == "tracker_test").first()

    # Создаем привычку
    habit = create_habit(db, user.id, "Зарядка")
    print(f"Создана привычка: {habit.title}")

    # --- Тест 1: Трекинг и серия ---
    print("\n--- Тест: Отметка выполнения и подсчет серии ---")
    today = date.today()
    yesterday = today - timedelta(days=1)
    two_days_ago = today - timedelta(days=2)

    # Отмечаем 3 дня подряд (2 дня назад, вчера, сегодня)
    mark_habit_completed(db, habit.id, user.id, target_date=two_days_ago)
    mark_habit_completed(db, habit.id, user.id, target_date=yesterday)
    mark_habit_completed(db, habit.id, user.id, target_date=today)
    
    streak = calculate_streak(db, habit.id)
    print(f"✅ Серия (streak): {streak} (ожидается 3)")

    # Отменяем вчерашний день, серия должна прерваться
    unmark_habit_completed(db, habit.id, user.id, target_date=yesterday)
    streak_after_unmark = calculate_streak(db, habit.id)
    print(f"✅ Серия после отмены: {streak_after_unmark} (ожидается 1, т.к. сегодня отмечено, а вчера нет)")

    # --- Тест 2: Архивация и очистка ---
    print("\n--- Тест: Архивация и очистка ---")
    habit2 = create_habit(db, user.id, "Старая привычка")
    archive_habit(db, habit2.id, user.id)
    
    active = get_user_habits(db, user.id, include_archived=False)
    print(f"✅ Активных привычек: {len(active)} (ожидается 1)")

    # Очищаем архив (удаляем всё из архива)
    deleted_count = clear_archive(db, user.id, days_old=None)
    print(f"✅ Удалено из архива: {deleted_count} (ожидается 1)")

    db.close()
    print("\nТестирование трекинга завершено.")

if __name__ == "__main__":
    run_tracking_test()