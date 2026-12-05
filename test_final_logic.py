# test_final_logic.py
from database.session import SessionLocal
from services.auth_service import register_user, update_clear_period, UserAlreadyExistsError
from services.habit_service import (
    create_habit, archive_habit, unarchive_habit, 
    get_user_habits, get_habit_by_id
)
from database.models import User

def run_final_test():
    db = SessionLocal()
    
    # Подготовка
    try:
        user = register_user(db, "final_tester", "pass")
    except UserAlreadyExistsError:
        user = db.query(User).filter(User.username == "final_tester").first()

    print(f"Пользователь: {user.username}, текущий период очистки: {user.clear_period} дней")

    # --- Тест 1: Смена периода очистки ---
    print("\n--- 1. Обновление периода очистки ---")
    updated_user = update_clear_period(db, user.id, 7)
    print(f"✅ Новый период: {updated_user.clear_period} (ожидается 7)")

    # --- Тест 2: Восстановление из архива ---
    print("\n--- 2. Восстановление из архива ---")
    habit = create_habit(db, user.id, "Восстанавливаемая")
    archive_habit(db, habit.id, user.id)
    
    active_habits = get_user_habits(db, user.id, include_archived=False)
    print(f"Активных до восстановления: {len(active_habits)}")

    # Восстанавливаем
    restored_habit = unarchive_habit(db, habit.id, user.id)
    print(f"✅ Флаг is_archived после восстановления: {restored_habit.is_archived} (ожидается False)")

    active_after = get_user_habits(db, user.id, include_archived=False)
    print(f"✅ Активных после восстановления: {len(active_after)} (ожидается 2, т.к. была еще одна или эта)")

    db.close()
    print("\nТестирование завершено.")

if __name__ == "__main__":
    run_final_test()