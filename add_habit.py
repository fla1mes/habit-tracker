import flet as ft
import theme

from database.session import SessionLocal
from database.models import User
from services.habit_service import create_habit

def build_add_habit_view(page: ft.Page, on_back):

    page.scroll = ft.ScrollMode.AUTO

    def get_content_width():
        if page.width:
            return min(page.width - 40, 400)
        return 400

    back_button = ft.IconButton(
        icon=ft.Icons.ARROW_BACK,
        icon_color=theme.TEXT,
        icon_size=24,
        on_click=lambda e: on_back()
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

    name_block = ft.Column(
        controls=[
            ft.Text("Название", size=theme.TEXT_SIZE, color=theme.TEXT),
            name_field
        ],
        spacing=8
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

    period_block = ft.Column(
        controls=[
            ft.Text("Периодичность", size=theme.TEXT_SIZE, color=theme.TEXT),
            period_field
        ],
        spacing=8
    )

    days = [
        ("Пн", "Понедельник"),
        ("Вт", "Вторник"),
        ("Ср", "Среда"),
        ("Чт", "Четверг"),
        ("Пт", "Пятница"),
        ("Сб", "Суббота"),
        ("Вс", "Воскресенье")
    ]

    day_checkboxes = [
        ft.Checkbox(label=short_name, value=False)
        for short_name, full_name in days
    ]

    weekly_block = ft.Column(
        controls=[
            ft.Text("Дни выполнения", size=theme.TEXT_SIZE, color=theme.TEXT),
            ft.Row(controls=day_checkboxes[:4], spacing=8),
            ft.Row(controls=day_checkboxes[4:], spacing=8)
        ],
        spacing=5,
        visible=False
    )

    month_day_field = ft.Dropdown(
        hint_text="Выберите число",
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
            ft.DropdownOption(key=str(day), text=str(day))
            for day in range(1, 32)
        ]
    )

    monthly_block = ft.Column(
        controls=[
            ft.Text("Число месяца", size=theme.TEXT_SIZE, color=theme.TEXT),
            month_day_field
        ],
        spacing=8,
        visible=False
    )

    message = ft.Text(
        size=theme.TEXT_SIZE,
        text_align=ft.TextAlign.CENTER
    )

    def change_period(e):
        weekly_block.visible = period_field.value == "weekly"
        monthly_block.visible = period_field.value == "monthly"
        message.value = ""
        page.update()


    period_field.on_select = change_period

    def save_habit(e):
        name = (name_field.value or "").strip()
        period = period_field.value

        if not name:
            message.value = "Введите название привычки!"
            message.color = theme.DANGER

        elif period == "weekly" and not any(
            checkbox.value for checkbox in day_checkboxes
        ):
            message.value = "Выберите хотя бы один день недели!"
            message.color = theme.DANGER

        elif period == "monthly" and not month_day_field.value:
            message.value = "Выберите число месяца!"
            message.color = theme.DANGER

        else:
            frequency_values = {
                "daily": 1,
                "weekly": 7,
                "monthly": 30
            }

            db = SessionLocal()

            try:
                user = db.query(User).filter(
                    User.username == page.user_name
                ).first()

                if user is None:
                    raise ValueError("Пользователь не найден")

                create_habit(
                    db=db,
                    user_id=user.id,
                    title=name,
                    frequency_days=frequency_values[period]
                )

                message.value = "Привычка сохранена!"
                message.color = theme.SUCCESS
                page.update()

                on_back()
                return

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
            ft.Container(height=20),
            name_block,
            period_block,
            weekly_block,
            monthly_block,
            ft.Container(height=10),
            save_button,
            message
        ],
        spacing=12,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER
    )

    content_container = ft.Container(
        content=content,
        width=get_content_width()
    )

    screen_container = ft.Container(
        content=content_container,
        expand=True,
        alignment=ft.Alignment.TOP_CENTER,
        padding=20
    )

    def resize_page(e):
        content_container.width = get_content_width()
        page.update()

    page.on_resize = resize_page

    return screen_container