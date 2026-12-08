import flet as ft
import theme

def build_edit_habit_view(
    page: ft.Page,
    habit,
    on_back,
    on_save,
    on_archive,
    on_delete
):
    page.bgcolor = theme.BACKGROUND
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    def get_content_width():
        if page.width:
            return min(page.width - 40, 400)
        return 400

    periods = {
        "Ежедневно": "daily",
        "Еженедельно": "weekly",
        "Ежемесячно": "monthly"
    }

    current_period = habit.get("period", "Ежедневно")

    if current_period not in periods:
        current_period = "Ежедневно"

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
                "Редактировать привычку",
                size=theme.TITLE_SIZE,
                weight=ft.FontWeight.BOLD,
                color=theme.TEXT,
                font_family=theme.FONT,
                expand=True,
                text_align=ft.TextAlign.CENTER
            ),
            ft.Container(width=48)
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER
    )

    name_field = ft.TextField(
        value=habit.get("name", ""),
        width=theme.INPUT_WIDTH,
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
        color=theme.TEXT,
    )

    period_field = ft.Dropdown(
        value=periods[current_period],
        width=theme.INPUT_WIDTH,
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
                color=theme.TEXT,
                font_family=theme.FONT
            ),
            name_field
        ],
        spacing=5
    )

    period_block = ft.Column(
        controls=[
            ft.Text(
                "Периодичность",
                size=theme.TEXT_SIZE,
                color=theme.TEXT,
                font_family=theme.FONT
            ),
            period_field
        ],
        spacing=5
    )

    message = ft.Text(
        "",
        size=theme.SMALL_TEXT_SIZE,
        color=theme.TEXT_SECONDARY,
        font_family=theme.FONT
    )

    def save_habit(e):
        name = name_field.value.strip() if name_field.value else ""
        period = period_field.value

        if not name:
            message.value = "Введите название привычки"
            message.color = theme.DANGER
            page.update()
            return

        if not period:
            message.value = "Выберите периодичность"
            message.color = theme.DANGER
            page.update()
            return

        period_names = {
            "daily": "Ежедневно",
            "weekly": "Еженедельно",
            "monthly": "Ежемесячно"
        }

        habit["name"] = name
        habit["period"] = period_names[period]

        on_save(habit)

    def archive_habit(e):
        def confirm_archive(e):
            page.pop_dialog()
            on_archive(habit)

        page.show_dialog(
            ft.AlertDialog(
                modal=True,
                title=ft.Text("Переместить в архив?"),
                content=ft.Text(
                    "Привычка будет перемещена в архив."
                ),
                actions=[
                    ft.TextButton(
                        "Отмена",
                        on_click=lambda e: page.pop_dialog()
                    ),
                    ft.TextButton(
                        "Переместить",
                        on_click=confirm_archive
                    )
                ]
            )
        )

        def delete_habit(e):
            def confirm_delete(e):
                page.pop_dialog()
                on_delete(habit)

            page.show_dialog(
                ft.AlertDialog(
                    modal=True,
                    title=ft.Text("Удалить привычку?"),
                    content=ft.Text(
                        "Это действие нельзя будет отменить."
                    ),
                    actions=[
                        ft.TextButton(
                            "Отмена",
                            on_click=lambda e: page.pop_dialog()
                        ),
                        ft.TextButton(
                            "Удалить",
                            on_click=confirm_delete
                        )
                    ]
                )
            )

        save_button = ft.Button(
            content="Сохранить изменения",
            width=theme.BUTTON_WIDTH,
            height=theme.BUTTON_HEIGHT,
            bgcolor=theme.PRIMARY,
            color=theme.BACKGROUND,
            on_click=save_habit
        )

        archive_button = ft.Button(
            content="В архив",
            width=theme.BUTTON_WIDTH,
            height=theme.BUTTON_HEIGHT,
            bgcolor=theme.INPUT_BG,
            color=theme.TEXT,
            on_click=archive_habit
        )

        delete_button = ft.Button(
            content="Удалить привычку",
            width=theme.BUTTON_WIDTH,
            height=theme.BUTTON_HEIGHT,
            bgcolor=theme.DANGER_BG,
            color=theme.DANGER,
            on_click=delete_habit
        )

        content = ft.Column(
            controls=[
                header,
                ft.Container(height=20),
                name_block,
                ft.Container(height=12),
                period_block,
                ft.Container(height=10),
                message,
                ft.Container(height=15),
                save_button,
                ft.Container(height=10),
                archive_button,
                ft.Container(height=10),
                delete_button
            ],
            spacing=5,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True
        )

        return ft.Container(
            content=content,
            width=get_content_width(),
            bgcolor=theme.BACKGROUND
        )






