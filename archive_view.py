import flet as ft
import theme
from datetime import datetime
from database.session import SessionLocal
from services.habit_service import get_user_habits, clear_archive, unarchive_habit
from database.models import User

def build_archive_view(page: ft.Page, user_name: str, on_settings, on_tab_change):
    """
    Экран «Архив» с полным подключением к БД.
    """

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

    # Загрузка архивных привычек из БД
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == user_name).first()
        if user:
            habits_db = get_user_habits(db, user.id, include_archived=True)
            habits = [
                {"id": h.id, "name": h.title, "archived_date": h.created_at.strftime("%d %B")}
                for h in habits_db if h.is_archived
            ]
        else:
            habits = []
    finally:
        db.close()

    #Список привычек
    habit_list = ft.Column(spacing=10)

    def create_habit_card(habit):
        def on_restore(e, habit_id=habit["id"]):
            db = SessionLocal()
            try:
                user = db.query(User).filter(User.username == user_name).first()
                if user:
                    unarchive_habit(db, habit_id, user.id)
            finally:
                db.close()
            page.clean()
            page.add(build_archive_view(page, user_name, on_settings, on_tab_change))

        card = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.ARCHIVE, color=theme.TEXT_SECONDARY, size=22),
                    ft.Column(
                        controls=[
                            ft.Text(
                                habit["name"],
                                size=theme.TEXT_SIZE,
                                color=theme.TEXT,
                                font_family=theme.FONT,
                            ),
                            ft.Text(
                                f"Архив: {habit['archived_date']}",
                                size=theme.SMALL_TEXT_SIZE,
                                color=theme.TEXT_SECONDARY,
                                font_family=theme.FONT,
                            ),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.TextButton(
                        content="Восстановить",
                        style=ft.ButtonStyle(
                            color=theme.PRIMARY,
                            padding=ft.Padding(left=5, top=0, right=5, bottom=0),
                        ),
                        on_click=on_restore,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor=theme.INPUT_BG,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=theme.INPUT_RADIUS,
            padding=12,
        )
        return card

    for habit in habits:
        habit_list.controls.append(create_habit_card(habit))

    #Диалог очистки архива
    def close_dialog(e):
        page.pop_dialog()
        page.update()

    def confirm_clear(e):
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.username == user_name).first()
            if user:
                clear_archive(db, user.id)
        finally:
            db.close()
        page.pop_dialog()
        page.update()
        page.clean()
        page.add(build_archive_view(page, user_name, on_settings, on_tab_change))

    dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("Удалить все архивные записи?", size=theme.TEXT_SIZE, color=theme.TEXT),
        content=ft.Text("Это действие нельзя отменить.", size=theme.SMALL_TEXT_SIZE, color=theme.TEXT_SECONDARY),
        actions=[
            ft.TextButton("Отмена", on_click=close_dialog),
            ft.TextButton("Удалить", on_click=confirm_clear, style=ft.ButtonStyle(color=theme.DANGER)),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )

    def open_dialog(e):
        page.show_dialog(dialog)
        page.update()

    #Кнопка "Очистить архив"
    clear_archive_button = ft.OutlinedButton(
        content="Очистить архив",
        style=ft.ButtonStyle(
            color=theme.DANGER,
            side=ft.BorderSide(1, theme.DANGER),
            shape=ft.RoundedRectangleBorder(radius=theme.BUTTON_RADIUS),
        ),
        on_click=open_dialog,
        width=theme.BUTTON_WIDTH,
        height=theme.BUTTON_HEIGHT,
    )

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
            create_tab("Активные"),
            create_tab("Выполненные"),
            create_tab("Архив", is_active=True)
        ],
        spacing=8
    )

    #Сборка экрана
    content = ft.Column(
        controls=[
            header,
            ft.Container(height=12),
            tabs,
            ft.Container(height=10),
            clear_archive_button,
            ft.Container(height=5),
            habit_list,
        ],
        spacing=5,
        expand=True,
    )

    return ft.Container(
        content=content,
        expand=True,
        bgcolor=theme.BACKGROUND,
        padding=20
    )





