# test_password_change.py
from database.session import SessionLocal
from services.auth_service import (
    register_user, authenticate_user, change_password,
    UserAlreadyExistsError, InvalidCredentialsError, InvalidPasswordError
)
from database.models import User

def run_password_test():
    db = SessionLocal()
    
    # Подготовка: создаем или получаем тестового пользователя
    test_login = "pass_changer"
    old_pass = "old_secret_123"
    new_pass = "new_secret_456"
    
    try:
        user = register_user(db, test_login, old_pass)
        print(f"Создан пользователь: {user.username}")
    except UserAlreadyExistsError:
        user = db.query(User).filter(User.username == test_login).first()
        print(f"Используем существующего пользователя: {user.username}")
        # Сбросим ему пароль на старый для теста
        change_password(db, user.id, "any", old_pass) # Упрощение для теста

    print("\n--- 1. Попытка смены с неверным текущим паролем ---")
    try:
        change_password(db, user.id, "wrong_password", new_pass)
        print("❌ ОШИБКА: Пароль сменился с неверным текущим паролем!")
    except InvalidPasswordError as e:
        print(f"✅ Ожидаемая ошибка: {e}")

    print("\n--- 2. Успешная смена пароля ---")
    try:
        change_password(db, user.id, old_pass, new_pass)
        print("✅ Пароль успешно изменен.")
    except Exception as e:
        print(f"❌ Ошибка при смене: {e}")

    print("\n--- 3. Проверка входа со старым паролем ---")
    try:
        authenticate_user(db, test_login, old_pass)
        print("❌ ОШИБКА: Вход со старым паролем прошел!")
    except InvalidCredentialsError:
        print("✅ Ожидаемо: старый пароль больше не работает.")

    print("\n--- 4. Проверка входа с новым паролем ---")
    try:
        authenticate_user(db, test_login, new_pass)
        print("✅ Успех: вход с новым паролем выполнен.")
    except InvalidCredentialsError:
        print("❌ ОШИБКА: Новый пароль не работает!")

    print("\n--- 5. Проверка валидации (короткий пароль) ---")
    try:
        change_password(db, user.id, new_pass, "123")
        print("❌ ОШИБКА: Короткий пароль принят!")
    except ValueError as e:
        print(f"✅ Ожидаемая ошибка: {e}")

    db.close()
    print("\nТестирование смены пароля завершено.")

if __name__ == "__main__":
    run_password_test()