import flet as ft
import theme
from datetime import datetime

def build_completed_view(page: ft.Page, user_name: str, on_tab_change):
    habits = [
        {"name": "Зарядка", "days": 7},
        {"name": "Читать 20 мин", "days": 7},
    ]

    habits_hidden = False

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
            ft.Icon(
                ft.Icons.SETTINGS,
                color=theme.TEXT,
                size=22
            )
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER
    )

    habit_list = ft.Column(
        spacing=10,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH
    )

    def create_habit_card(habit):
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(
                        ft.Icons.CHECK_CIRCLE,
                        color=theme.SUCCESS,
                        size=22
                    ),
                    ft.Text(
                        habit["name"],
                        size=theme.TEXT_SIZE,
                        color=theme.TEXT_SECONDARY,
                        font_family=theme.FONT,
                        expand=True
                    ),
                    ft.Text(
                        f"🔥 {habit['days']}",
                        size=theme.SMALL_TEXT_SIZE,
                        color=theme.ACCENT
                    )
                ],
                spacing=10
            ),
            bgcolor=theme.INPUT_BG,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=theme.INPUT_RADIUS,
            padding=12
        )

    def update_habits():
        habit_list.controls.clear()

        if not habits_hidden:
            for habit in habits:
                habit_list.controls.append(
                    create_habit_card(habit)
                )

    hide_text = ft.Text(
        "Скрыть выполненные",
        size=theme.SUBTITLE_SIZE,
        color=theme.TEXT_SECONDARY,
        font_family=theme.FONT
    )

    hide_icon = ft.Icon(
        ft.Icons.VISIBILITY,
        color=theme.TEXT_SECONDARY,
        size=18
    )

    def toggle_hidden(e):
        nonlocal habits_hidden

        habits_hidden = not habits_hidden

        if habits_hidden:
            hide_text.value = "Показать выполненные"
            hide_icon.name = ft.Icons.VISIBILITY_OFF
        else:
            hide_text.value = "Скрыть выполненные"
            hide_icon.name = ft.Icons.VISIBILITY

        update_habits()
        page.update()

    hide_button = ft.Container(
        content=ft.Row(
            controls=[hide_text, hide_icon],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        ),
        padding=ft.Padding.symmetric(vertical=8),
        on_click=toggle_hidden
    )

    def create_tab(name):
        is_active = name == "Выполненные"

        return ft.Container(
            content=ft.Text(
                name,
                size=theme.SUBTITLE_SIZE,
                color=ft.Colors.WHITE if is_active else theme.TEXT_SECONDARY,
                font_family=theme.FONT,
                text_align=ft.TextAlign.CENTER
            ),
            bgcolor=theme.PRIMARY if is_active else theme.INPUT_BG,
            border_radius=theme.BUTTON_RADIUS,


padding=10,
            alignment=ft.Alignment.CENTER,
            expand=True,
            on_click=lambda e: on_tab_change(name)
        )

    tabs = ft.Row(
        controls=[
            create_tab("Активные"),
            create_tab("Выполненные"),
            create_tab("Архив")
        ],
        spacing=8
    )

    update_habits()

    return ft.Container(
        content=ft.Column(
            controls=[
                header,
                ft.Container(height=12),
                tabs,
                ft.Container(height=10),
                hide_button,
                habit_list
            ],
            spacing=5,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH
        ),
        expand=True,
        bgcolor=theme.BACKGROUND,
        padding=20
    )