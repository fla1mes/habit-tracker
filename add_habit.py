import flet as ft
import theme

from database.session import SessionLocal
from services.habit_service import create_habit

def main(page: ft.Page):
    page.title = "Новая привычка"
    page.bgcolor = theme.BACKGROUND
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # Временно используем ID существующего пользователя.
    # Позже подключим ID пользователя после авторизации.
    USER_ID = 1

    def get_content_width():
        if page.width:
            return min(page.width - 40, 400)
        return 400

    back_button = ft.IconButton(
        icon=ft.Icons.ARROW_BACK,
        icon_color=theme.TEXT,
        icon_size=24,
        on_click=lambda e: print("Возврат назад")
    )

    header = ft.Row(
        controls=[
            back_button,
            ft.Text(
                "Новая привычка",
                size=theme.TITLE_SIZE,
                weight=ft.FontWeight.BOLD,
                color=theme.TEXT,
                expand=True,
                text_align=ft.TextAlign.CENTER
            ),
            ft.Container(width=48)
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER
    )

    name_field = ft.TextField(
        hint_text="Например: Пить воду",
        expand=True,
        height=theme.INPUT_HEIGHT,
        bgcolor=theme.INPUT_BG,
        border=ft.OutlineInputBorder(
            border_radius=theme.INPUT_RADIUS,
            side=ft.BorderSide(
                color=theme.BORDER,
                width=theme.INPUT_BORDER_WIDTH
            )
        ),
        text_size=theme.TEXT_SIZE
    )

    period_field = ft.Dropdown(
        value="daily",
        expand=True,
        height=theme.INPUT_HEIGHT,
        bgcolor=theme.INPUT_BG,
        border=ft.OutlineInputBorder(
            border_radius=theme.INPUT_RADIUS,
            side=ft.BorderSide(
                color=theme.BORDER,
                width=theme.INPUT_BORDER_WIDTH
            )
        ),
        text_size=theme.TEXT_SIZE,
        options=[
            ft.DropdownOption(key="daily", text="Ежедневно"),
            ft.DropdownOption(key="weekly", text="Еженедельно"),
            ft.DropdownOption(key="monthly", text="Ежемесячно")
        ]
    )

    name_block = ft.Column(
        controls=[
            ft.Text(
                "Название",
                size=theme.TEXT_SIZE,
                color=theme.TEXT
            ),
            name_field
        ],
        spacing=8
    )

    period_block = ft.Column(
        controls=[
            ft.Text(
                "Периодичность",
                size=theme.TEXT_SIZE,
                color=theme.TEXT
            ),
            period_field
        ],
        spacing=8
    )

    message = ft.Text(
        size=theme.TEXT_SIZE,
        text_align=ft.TextAlign.CENTER
    )

    def save_habit(e):
        name = (name_field.value or "").strip()
        period = period_field.value

        if not name:
            message.value = "Введите название привычки!"
            message.color = theme.DANGER
            page.update()
            return

        frequency_values = {
            "daily": 1,
            "weekly": 7,
            "monthly": 30
        }

        frequency_days = frequency_values.get(period)

        if frequency_days is None:
            message.value = "Выберите периодичность!"
            message.color = theme.DANGER
            page.update()
            return

        db = SessionLocal()

        try:
            create_habit(
                db=db,
                user_id=USER_ID,
                title=name,
                frequency_days=frequency_days
            )

            message.value = "Привычка успешно сохранена!"
            message.color = theme.SUCCESS
            name_field.value = ""

        except Exception as error:
            db.rollback()
            message.value = "Не удалось сохранить привычку."
            message.color = theme.DANGER
            print("Ошибка сохранения привычки:", error)

        finally:
            db.close()

        page.update()

    save_button = ft.Button(
        content="Сохранить привычку",
        width=220,
        height=45,
        bgcolor=theme.PRIMARY,
        color=theme.BACKGROUND,
        on_click=save_habit
    )

    content = ft.Column(
        controls=[
            header,
            ft.Container(height=25),
            name_block,
            period_block,
            ft.Container(height=15),
            save_button,
            message
        ],
        spacing=15,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER
    )

    content_container = ft.Container(
        content=content,
        width=get_content_width()
    )

    def resize_page(e):
        content_container.width = get_content_width()
        page.update()

    page.on_resize = resize_page
    page.add(content_container)

ft.run(main)