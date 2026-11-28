import flet as ft
import theme
from datetime import datetime

def main(page: ft.Page):
    page.title = "Выполненные привычки"
    page.bgcolor = theme.BACKGROUND
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO

    username = "Имя"

    habits = [
        {"name": "Зарядка", "days": 7},
        {"name": "Читать 20 мин", "days": 7},
    ]

    habits_hidden = False
    active_tab = "Выполненные"

    # Формирование сегодняшней даты
    months = [
        "января", "февраля", "марта", "апреля",
        "мая", "июня", "июля", "августа",
        "сентября", "октября", "ноября", "декабря"
    ]

    today = datetime.now()
    date_text = f"{today.day} {months[today.month - 1]}"

    # Приветствие и дата
    greeting = ft.Column(
        controls=[
            ft.Text(
                f"Привет, {username}",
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
        vertical_alignment = ft.CrossAxisAlignment.CENTER
    )

    # Список привычек
    habit_list = ft.Column(
        spacing=10,
        horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    )

    # Создание карточки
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
            padding=12,
            width = None
        )

    # Обновление привычек
    def update_habits():
        habit_list.controls.clear()

        if not habits_hidden:
            for habit in habits:
                habit_list.controls.append(
                    create_habit_card(habit)
                )

    # Кнопка скрытия выполненных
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

    # Область содержимого
    content = ft.Column(
        controls=[
            hide_button,
            habit_list
        ],
        spacing=10,
        horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    )

    # Создание вкладок
    tab_buttons = {}

    def create_tab(name):
        tab = ft.Container(
            content=ft.Text(
                name,
                size=theme.SUBTITLE_SIZE,
                color=theme.TEXT_SECONDARY,
                font_family=theme.FONT,
                text_align = ft.TextAlign.CENTER
            ),
            bgcolor=theme.INPUT_BG,
            border_radius=theme.BUTTON_RADIUS,
            padding=10,
            alignment=ft.Alignment.CENTER,
            expand=True
        )

        tab_buttons[name] = tab

        def select_tab(e):
            nonlocal active_tab, habits_hidden

            active_tab = name

            for tab_name, button in tab_buttons.items():
                button.bgcolor = (
                    theme.PRIMARY
                    if tab_name == active_tab
                    else theme.INPUT_BG
                )

                button.content.color = (
                    "#FFFFFF"
                    if tab_name == active_tab
                    else theme.TEXT_SECONDARY
                )

            # Кнопка скрытия только во вкладке выполненных
            hide_button.visible = active_tab == "Выполненные"

            if active_tab == "Выполненные":
                update_habits()
            else:
                habit_list.controls.clear()
                habit_list.controls.append(
                    ft.Text(
                        "Пока здесь ничего нет",
                        size=theme.TEXT_SIZE,
                        color=theme.TEXT_SECONDARY
                    )
                )

            page.update()

        tab.on_click = select_tab

        return tab

    tabs = ft.Row(
        controls=[
            create_tab("Активные"),
            create_tab("Выполненные"),
            create_tab("Архив")
        ],
        spacing=8
    )

    # Начальное выделение вкладки
    tab_buttons["Выполненные"].bgcolor = theme.PRIMARY
    tab_buttons["Выполненные"].content.color = "#FFFFFF"

    # Кнопка добавления
    add_button = ft.FloatingActionButton(
        icon=ft.Icons.ADD,
        bgcolor=theme.PRIMARY,
        foreground_color="#FFFFFF",
        shape = ft.CircleBorder(),
        width = 48,
        height = 48
    )

    # Сборка экрана
    page.add(
        ft.Column(
            controls=[
                header,
                ft.Container(height=12),
                tabs,
                ft.Container(height=10),
                content
            ],
            spacing=5,
            expand=True,
            horizontal_alignment = ft.CrossAxisAlignment.STRETCH
        )
    )

    page.floating_action_button = add_button

    hide_button.visible = True
    update_habits()
    page.update()

ft.run(main)