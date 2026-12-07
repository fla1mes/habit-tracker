import flet as ft
import theme

def main(page: ft.Page):
    page.title = "Новая привычка"
    page.bgcolor = theme.BACKGROUND
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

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
        ft.Checkbox(
            label=short_name,
            value=False
        )
        for short_name, full_name in days
    ]

    weekly_block = ft.Column(
        controls=[
            ft.Text(
                "Дни выполнения",
                size=theme.TEXT_SIZE,
                color=theme.TEXT
            ),
            ft.Row(
                controls=day_checkboxes,
                wrap=True,
                spacing=8,
                run_spacing=5
            )
        ],
        spacing=8,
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
            ft.Text(
                "Число месяца",
                size=theme.TEXT_SIZE,
                color=theme.TEXT
            ),
            month_day_field
        ],
        spacing=8,
        visible=False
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
            message.value = "Привычка сохранена!"
            message.color = theme.SUCCESS

            if period == "weekly":
                selected_days = [
                    full_name
                    for checkbox, (short_name, full_name)
                    in zip(day_checkboxes, days)
                    if checkbox.value
                ]
            else:
                selected_days = []

            month_day = (
                int(month_day_field.value)
                if period == "monthly"
                else None
            )

            print("Название:", name)
            print("Периодичность:", period)
            print("Дни недели:", selected_days)
            print("Число месяца:", month_day)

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
            weekly_block,
            monthly_block,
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