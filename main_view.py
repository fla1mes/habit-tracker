import flet as ft
import theme

from datetime import datetime, date
from database.session import SessionLocal
from database.models import User, HabitLog
from services.habit_service import mark_habit_completed, unmark_habit_completed

def build_main_view(
    page: ft.Page,
    user_name: str,
    habits,
    on_settings,
    on_add_habit,
    on_tab_change,
    on_habit_click
):
    months = [
        "января", "февраля", "марта", "апреля",
        "мая", "июня", "июля", "августа",
        "сентября", "октября", "ноября", "декабря"
    ]

    today = datetime.now()
    date_text = f"{today.day} {months[today.month - 1]}"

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

    habit_list = ft.Column(spacing=10)

    def is_habit_completed(habit_id):
        db = SessionLocal()
        try:
            log = db.query(HabitLog).filter(
                HabitLog.habit_id == habit_id,
                HabitLog.completed_date == date.today()
            ).first()
            return log is not None
        finally:
            db.close()

    def toggle_habit(habit, e):
        db = SessionLocal()

        try:
            user = db.query(User).filter(
                User.username == user_name
            ).first()

            if user is None:
                raise ValueError("Пользователь не найден")

            habit_id = habit["id"]

            if e.control.value:
                mark_habit_completed(
                    db,
                    habit_id,
                    user.id
                )
            else:
                unmark_habit_completed(
                    db,
                    habit_id,
                    user.id
                )

        except Exception as error:
            e.control.value = not e.control.value
            print(f"Ошибка сохранения выполнения: {error}")

        finally:
            db.close()

        page.update()

    def create_habit_card(habit):
        completed = is_habit_completed(habit["id"])

        checkbox = ft.Checkbox(
            value=completed,
            check_color=theme.SUCCESS,
            fill_color=ft.Colors.TRANSPARENT,
            border_side=ft.BorderSide(
                1,
                theme.TEXT_SECONDARY
            ),
            on_change=lambda e: toggle_habit(habit, e)
        )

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
                            ft.Icon(
                                ft.Icons.LOCAL_FIRE_DEPARTMENT,
                                color=theme.ACCENT,
                                size=16
                            ),
                            ft.Text(
                                str(habit.get("streak", 0)),
                                size=theme.SMALL_TEXT_SIZE,
                                color=theme.TEXT_SECONDARY,
                                weight=ft.FontWeight.BOLD,
                                font_family=theme.FONT


)
                        ],
                        spacing=2
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER
            ),
            bgcolor=theme.INPUT_BG,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=theme.INPUT_RADIUS,
            padding=12,
            on_click=lambda e: on_habit_click(habit),
            ink=False
        )

        return card

    for habit in habits:
        habit_list.controls.append(
            create_habit_card(habit)
        )

    def create_tab(name, is_active=False):
        return ft.Container(
            content=ft.Text(
                name,
                size=theme.SUBTITLE_SIZE,
                color=(
                    ft.Colors.WHITE
                    if is_active
                    else theme.TEXT_SECONDARY
                ),
                font_family=theme.FONT
            ),
            bgcolor=(
                theme.PRIMARY
                if is_active
                else theme.INPUT_BG
            ),
            border_radius=theme.BUTTON_RADIUS,
            padding=10,
            alignment=ft.Alignment.CENTER,
            expand=True,
            on_click=lambda e: on_tab_change(name)
        )

    tabs = ft.Row(
        controls=[
            create_tab("Активные", is_active=True),
            create_tab("Выполненные"),
            create_tab("Архив")
        ],
        spacing=8
    )

    add_habit_button = ft.Button(
        content="Добавить привычку",
        width=theme.BUTTON_WIDTH,
        height=theme.BUTTON_HEIGHT,
        bgcolor=theme.PRIMARY,
        color=theme.BACKGROUND,
        on_click=lambda e: on_add_habit()
    )

    content = ft.Column(
        controls=[
            header,
            ft.Container(height=12),
            tabs,
            ft.Container(height=10),
            habit_list,
            ft.Container(height=15),
            add_habit_button
        ],
        spacing=5,
        expand=True,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER
    )

    return ft.Container(
        content=content,
        expand=True,
        bgcolor=theme.BACKGROUND,
        padding=20
    )