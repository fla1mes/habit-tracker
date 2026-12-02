import flet as ft
import theme
from datetime import datetime
from database.session import SessionLocal
from services.habit_service import get_user_habits, calculate_streak, mark_habit_completed, unmark_habit_completed
from database.models import User


def build_main_view(page: ft.Page, user_name: str, on_settings, on_add_habit, on_tab_change, on_habit_click):
    """
    Главный экран (вкладка "Активные") строго по макету.
    user_name - имя пользователя
    on_settings - заглушка для шестерёнки
    on_add_habit - заглушка для кнопки "+"
    on_tab_change - заглушка для переключения вкладок
    on_habit_click - заглушка для нажатия на привычку (переход на экран детали)
    """

    #получаем привычки пользователя
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == user_name).first()
        if user:
            habits_db = get_user_habits(db, user.id, include_archived=False)
            habits = []
            for h in habits_db:
                streak = calculate_streak(db, h.id)
                habits.append({
                    "id": h.id,
                    "name": h.title,
                    "streak": streak,
                })
        else:
            habits = []
    finally:
        db.close()

    #Дата
    months = [
        "января", "февраля", "марта", "апреля",
        "мая", "июня", "июля", "августа",
        "сентября", "октября", "ноября", "декабря"
    ]
    today = datetime.now()
    date_text = f"{today.day} {months[today.month - 1]}"

    #Шапка: приветствие + шестерёнка
    greeting = ft.Column(
        controls=[
            ft.Text(
                f"Привет, {user_name}",
                size=theme.TITLE_SIZE,
                weight=ft.FontWeight.BOLD,
                color=theme.TEXT,
                font_family=theme.FONT
            ),
            ft.Text(
                date_text,
                size=theme.SMALL_TEXT_SIZE,
                color=theme.TEXT_SECONDARY,
                font_family=theme.FONT
            )
        ],
        spacing=3
    )

    header = ft.Row(
        controls=[
            greeting,
            ft.IconButton(
                icon=ft.Icons.SETTINGS,
                icon_color=theme.TEXT,
                icon_size=22,
                on_click=lambda e: on_settings()
            )
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

    # Список привычек
    habit_list = ft.Column(spacing=10)

    def create_habit_card(habit):
        def on_checkbox_change(e, habit_id=habit["id"]):
            db = SessionLocal()
            try:
                user = db.query(User).filter(User.username == user_name).first()
                if user:
                    if e.control.value:
                        mark_habit_completed(db, habit_id, user.id)
                    else:
                        unmark_habit_completed(db, habit_id, user.id)
            finally:
                db.close()
            page.update()

        checkbox = ft.Checkbox(
            value=False,
            check_color=theme.SUCCESS,
            fill_color=ft.Colors.TRANSPARENT,
            border_side=ft.BorderSide(1, theme.TEXT_SECONDARY),
            on_change=on_checkbox_change,
        )

        # Контейнер карточки
        card = ft.Container(
            content=ft.Row(
                controls=[
                    checkbox,
                    ft.Text(
                        habit["name"],
                        size=theme.TEXT_SIZE,
                        color=theme.TEXT,
                        font_family=theme.FONT,
                        expand=True
                    ),
                    ft.Row(
                        controls=[
                            ft.Icon(ft.Icons.LOCAL_FIRE_DEPARTMENT, color=theme.ACCENT, size=16),
                            ft.Text(
                                str(habit["streak"]),
                                size=theme.SMALL_TEXT_SIZE,
                                color=theme.TEXT_SECONDARY,
                                weight=ft.FontWeight.BOLD,
                                font_family=theme.FONT
                            ),
                        ],
                        spacing=2,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor=theme.INPUT_BG,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=theme.INPUT_RADIUS,
            padding=12,
            on_click=lambda e: on_habit_click(habit),
            ink=False,
        )
        return card

    for habit in habits:
        habit_list.controls.append(create_habit_card(habit))

    # Вкладки
    tab_buttons = {}

    def create_tab(name, is_active=False):
        tab = ft.Container(
            content=ft.Text(
                name,
                size=theme.SUBTITLE_SIZE,
                color=ft.Colors.WHITE if is_active else theme.TEXT_SECONDARY,
                font_family=theme.FONT
            ),
            bgcolor=theme.PRIMARY if is_active else theme.INPUT_BG,
            border_radius=theme.BUTTON_RADIUS,
            padding=10,
            alignment=ft.Alignment.CENTER,
            expand=True,
            on_click=lambda e: on_tab_change(name)
        )
        tab_buttons[name] = tab
        return tab

    tabs = ft.Row(
        controls=[
            create_tab("Активные", is_active=True),
            create_tab("Выполненные"),
            create_tab("Архив")
        ],
        spacing=8
    )

    # Сборка экрана
    content = ft.Column(
        controls=[
            header,
            ft.Container(height=12),
            tabs,
            ft.Container(height=10),
            habit_list
        ],
        spacing=5,
        expand=True
    )

    return ft.Container(
        content=content,
        expand=True,
        bgcolor=theme.BACKGROUND,
        padding=20
    )