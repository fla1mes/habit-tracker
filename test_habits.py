# test_habits.py
from database.session import SessionLocal
from services.auth_service import register_user, UserAlreadyExistsError
from services.habit_service import (
    create_habit, get_user_habits, get_habit_by_id, 
    update_habit_title, archive_habit, delete_habit,
    HabitNotFoundError
)

def run_habit_test():
    db = SessionLocal()

    # 1. Создаем или получаем тестового пользователя
    try:
        user = register_user(db, "habit_tester", "pass123")
    except UserAlreadyExistsError:
        # Если уже есть, просто достаем из БД
        from database.models import User
        user = db.query(User).filter(User.username == "habit_tester").first()

    print(f"Пользователь: {user.username} (id={user.id})")

    print("\n--- 1. Создание привычек ---")
    h1 = create_habit(db, user.id, "Пить воду")
    h2 = create_habit(db, user.id, "Читать 20 минут")
    print(f"✅ Создано: {h1.title}, {h2.title}")

    print("\n--- 2. Получение списка активных привычек ---")
    habits = get_user_habits(db, user.id)
    for h in habits:
        print(f" - {h.title} (в архиве: {h.is_archived})")

    print("\n--- 3. Обновление названия ---")
    updated_h1 = update_habit_title(db, h1.id, user.id, "Пить 2 литра воды")
    print(f"✅ Новое название: {updated_h1.title}")

    print("\n--- 4. Отправка в архив ---")
    archive_habit(db, h2.id, user.id)
    active_habits = get_user_habits(db, user.id, include_archived=False)
    print(f"✅ Активных привычек после архивации: {len(active_habits)} (должно быть 1)")

    print("\n--- 5. Проверка архива ---")
    all_habits = get_user_habits(db, user.id, include_archived=True)
    print(f"✅ Всего привычек (с архивом): {len(all_habits)} (должно быть 2)")

    print("\n--- 6. Удаление привычки ---")
    delete_habit(db, h1.id, user.id)
    print("✅ Привычка удалена")
    
    # Проверяем, что ее нет
    try:
        get_habit_by_id(db, h1.id, user.id)
        print("❌ ОШИБКА: Привычка все еще существует!")
    except HabitNotFoundError as e:
        print(f"✅ Ожидаемая ошибка: {e}")

    db.close()
    print("\nТестирование CRUD привычек завершено.")

if __name__ == "__main__":
    run_habit_test()