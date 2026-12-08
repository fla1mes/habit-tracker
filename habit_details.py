import flet as ft
import theme

from datetime import date, timedelta
from database.session import SessionLocal
from database.models import User, HabitLog
from services.habit_service import (
    get_habit_by_id,
    calculate_streak,
    mark_habit_completed
)

def build_habit_details_view(page: ft.Page, habit, on_back, on_edit):
    page.bgcolor = theme.BACKGROUND
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    def get_content_width():
        if page.width:
            return min(page.width - 40, 400)
        return 400

    user_name = page.user_name
    habit_id = habit.get("id") if isinstance(habit, dict) else getattr(habit, "id", None)

    period_names = {
        1: "Ежедневно",
        7: "Еженедельно",
        30: "Ежемесячно"
    }

    user_id = None
    habit_name = "Привычка не найдена"
    habit_period = "—"
    streak = 0

    db = SessionLocal()

    try:
        user = db.query(User).filter(User.username == user_name).first()

        if user is None:
            raise ValueError("Пользователь не найден")

        if habit_id is None:
            raise ValueError("Не передан ID привычки")

        user_id = user.id
        db_habit = get_habit_by_id(db, habit_id, user_id)

        habit_name = db_habit.title
        habit_period = period_names.get(
            db_habit.frequency_days, "Ежедневно"
        )
        streak = calculate_streak(db, habit_id)

    except Exception as error:
        print("Ошибка загрузки привычки:", error)
        if isinstance(habit, dict):
            habit_name = habit.get("name", habit_name)
            habit_period = habit.get("period", habit_period)
            streak = habit.get("streak", 0)

    finally:
        db.close()

    back_button = ft.IconButton(
        icon=ft.Icons.ARROW_BACK,
        icon_color=theme.TEXT,
        icon_size=24,
        on_click=lambda e: on_back()
    )

    edit_button = ft.IconButton(
        icon=ft.Icons.EDIT_OUTLINED,
        icon_color=theme.PRIMARY,
        icon_size=22,
        on_click=lambda e: on_edit(habit)
    )

    header = ft.Row(
        controls=[
            back_button,
            ft.Text(
                habit_name,
                size=theme.TITLE_SIZE,
                weight=ft.FontWeight.BOLD,
                color=theme.TEXT,
                expand=True,
                text_align=ft.TextAlign.CENTER
            ),
            edit_button
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER
    )

    period_label = ft.Text(
        "Периодичность",
        size=theme.SUBTITLE_SIZE,
        color=theme.TEXT_SECONDARY
    )

    period_value = ft.Text(
        habit_period,
        size=theme.HEADING_SIZE,
        color=theme.TEXT,
        weight=ft.FontWeight.BOLD
    )

    streak_label = ft.Text(
        "Текущая серия",
        size=theme.SUBTITLE_SIZE,
        color=theme.TEXT_SECONDARY
    )

    streak_value = ft.Text(
        f"🔥 {streak} дней",
        size=theme.TITLE_SIZE,
        color=theme.TEXT,
        weight=ft.FontWeight.BOLD
    )

    info_card = ft.Container(
        content=ft.Column(
            controls=[
                period_label,
                period_value,
                ft.Container(height=5),
                ft.Divider(color=theme.BORDER, height=1),
                streak_label,
                streak_value
            ],
            spacing=8
        ),
        bgcolor=theme.INPUT_BG,
        border_radius=theme.INPUT_RADIUS,
        padding=18,
        width=get_content_width()
    )

    history_title = ft.Text(
        "История выполнения",
        size=theme.HEADING_SIZE,
        color=theme.TEXT,
        weight=ft.FontWeight.BOLD
    )

    weekdays = [
        "Понедельник",
        "Вторник",
        "Среда",
        "Четверг",
        "Пятница",
        "Суббота",
        "Воскресенье"
    ]

    today = date.today()
    days = []

    def load_history():
        days.clear()

        if user_id is None or habit_id is None:
            return

        db = SessionLocal()

        try:
            logs = db.query(HabitLog).filter(
                HabitLog.habit_id == habit_id
            ).all()

            completed_dates = {
                log.completed_date for log in logs
            }

            for offset in range(6, -1, -1):
                current_date = today - timedelta(days=offset)

                days.append((
                    weekdays[current_date.weekday()],
                    current_date in completed_dates
                ))

        finally:
            db.close()

    load_history()

    history_list = ft.Column(spacing=12)

    def update_history():
        history_list.controls.clear()

        for day, completed in days:
            if completed:
                icon = ft.Icons.CHECK_CIRCLE
                icon_color = theme.SUCCESS
                status = "Выполнено"
            else:
                icon = ft.Icons.CIRCLE_OUTLINED
                icon_color = theme.TEXT_SECONDARY
                status = "Не выполнено"

            history_list.controls.append(
                ft.Row(
                    controls=[
                        ft.Text(
                            day,
                            size=theme.TEXT_SIZE,
                            color=theme.TEXT
                        ),
                        ft.Container(expand=True),
                        ft.Text(
                            status,
                            size=theme.SMALL_TEXT_SIZE,
                            color=theme.TEXT_SECONDARY
                        ),
                        ft.Icon(
                            icon=icon,
                            color=icon_color,
                            size=20
                        )
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER
                )
            )

    update_history()

    message = ft.Text(
        size=theme.TEXT_SIZE,
        text_align=ft.TextAlign.CENTER
    )

    def mark_completed(e):
        if user_id is None or habit_id is None:
            message.value = "Не удалось определить привычку или пользователя"
            message.color = theme.DANGER
            page.update()
            return

        db = SessionLocal()

        try:
            mark_habit_completed(db, habit_id, user_id)

            new_streak = calculate_streak(db, habit_id)
            streak_value.value = f"🔥 {new_streak} дней"

            message.value = "Привычка выполнена!"
            message.color = theme.SUCCESS

            load_history()
            update_history()

        except Exception as error:
            db.rollback()
            message.value = "Не удалось отметить выполнение"
            message.color = theme.DANGER
            print("Ошибка:", error)

        finally:
            db.close()

        page.update()

    complete_button = ft.Button(
        content="Отметить выполнение",
        height=theme.BUTTON_HEIGHT,
        bgcolor=theme.PRIMARY,
        color=theme.BACKGROUND,
        on_click=mark_completed
    )

    content = ft.Column(
        controls=[
            header,
            ft.Container(height=20),
            info_card,
            ft.Container(height=25),
            history_title,
            history_list,
            ft.Container(height=20),
            complete_button,
            message
        ],
        spacing=15,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH
    )

    content_container = ft.Container(
        content=content,
        width=get_content_width()
    )

    def resize_page(e):
        content_container.width = get_content_width()
        info_card.width = get_content_width()
        page.update()

    page.on_resize = resize_page

    return content_container