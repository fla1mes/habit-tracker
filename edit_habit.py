import flet as ft
import theme

def main(page: ft.Page):
    page.title = "Редактировать привычку"
    page.bgcolor = theme.BACKGROUND
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    def get_content_width():
        if page.width:
            return min(page.width - 40, 400)
        return 400

    back_button = ft.IconButton(
        icon = ft.Icons.ARROW_BACK,
        icon_color = theme.TEXT,
        icon_size = 24,
        on_click = lambda e: print("Возврат назад")
    )

    header = ft.Row(
        controls = [
            back_button,
            ft.Text(
                "Редактировать привычку",
                size = theme.TITLE_SIZE,
                weight = ft.FontWeight.BOLD,
                color = theme.TEXT,
                expand = True,
                text_align = ft.TextAlign.CENTER
            ),
            ft.Container(width = 48)
        ],
        vertical_alignment = ft.CrossAxisAlignment.CENTER
    )

    name_field = ft.TextField(
        value = "Пить воду",
        expand = True,
        height = theme.INPUT_HEIGHT,
        bgcolor = theme.INPUT_BG,
        border = ft.OutlineInputBorder(
            border_radius = theme.INPUT_RADIUS,
            side = ft.BorderSide(
                color = theme.BORDER,
                width = theme.INPUT_BORDER_WIDTH
            )
        ),
        text_size = theme.TEXT_SIZE
    )

    period_field = ft.Dropdown(
        value = "daily",
        expand = True,
        height = theme.INPUT_HEIGHT,
        bgcolor = theme.INPUT_BG,
        border = ft.OutlineInputBorder(
            border_radius = theme.INPUT_RADIUS,
            side = ft.BorderSide(
                color = theme.BORDER,
                width = theme.INPUT_BORDER_WIDTH
            )
        ),
        text_size = theme.TEXT_SIZE,
        options = [
            ft.DropdownOption(key = "daily", text = "Ежедневно"),
            ft.DropdownOption(key = "weekly", text="Еженедельно"),
            ft.DropdownOption(key = "monthly", text="Ежемесячно"),
        ]
    )

    name_block = ft.Column(
        controls = [
            ft.Text(
                "Название",
                size = theme.TEXT_SIZE,
                color = theme.TEXT_SECONDARY
            ),
            name_field
        ],
        spacing = 5,
        horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    )

    period_block = ft.Column(
        controls = [
            ft.Text(
                "Периодичность",
                size = theme.TEXT_SIZE,
                color = theme.TEXT_SECONDARY
            ),
            period_field
        ],
        spacing = 5,
        horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    )

    message = ft.Text(
        size = theme.TEXT_SIZE,
        text_align = ft.TextAlign.CENTER
    )

    def save_habit(e):
        name = name_field.value.strip()
        period = period_field.value

        if not name:
            message.value = "Введите название привычки!"
            message.color = theme.DANGER

        elif not period:
            message.value = "Выберите периодичность!"
            message.color = theme.DANGER

        else:
            message.value = "Изменение сохранены!"
            message.color = theme.SUCCESS

            print("Новое название:", name)
            print("Новая периодичность:", period)

        page.update()

    def archive_habit(e):
        def confirm_archive(e):
            print("Привычка перемещена в архив")
            page.pop_dialog()

        def cancel_archive(e):
            page.pop_dialog()

        page.show_dialog(
            ft.AlertDialog(
                modal = True,
                title = ft.Text("Переместить в архив?"),
                content = ft.Text(
                    "Привычка будет перемещена в архив."
                ),
                actions = [
                    ft.TextButton(
                        "Отмена",
                        on_click = cancel_archive
                    ),
                    ft.TextButton(
                        "В архив",
                        on_click = confirm_archive
                    )
                ]
            )
        )

    def delete_habit(e):
        def confirm_delete(e):
            print("Привычка удалена"),
            page.pop_dialog()

        def cancel_delete(e):
            page.pop_dialog()

        page.show_dialog(
            ft.AlertDialog(
                modal = True,
                title = ft.Text("Удалить привычку?"),
                content = ft.Text(
                    "Вы действительно хотите удалить эту привычку?"
                ),
                actions = [
                    ft.TextButton(
                        "Отмена",
                        on_click = cancel_delete
                    ),
                    ft.TextButton(
                        "Удалить",
                        on_click = confirm_delete
                    )
                ]
            )
        )

    save_button = ft.Button(
        content = "Сохранить изменения",
        height = theme.BUTTON_HEIGHT,
        bgcolor = theme.PRIMARY,
        color = theme.BACKGROUND,
        on_click = save_habit
    )

    archive_button = ft.Button(
        content = "Переместить в архив",
        height = theme.BUTTON_HEIGHT,
        bgcolor = theme.INPUT_BG,
        color = theme.TEXT,
        on_click = archive_habit
    )

    delete_button = ft.Button(
        content = "Удалить привычку",
        height = theme.BUTTON_HEIGHT,
        bgcolor = theme.DANGER_BG,
        color = theme.DANGER,
        on_click = delete_habit
    )

    content = ft.Column(
        controls = [
            header,
            ft.Container(height = 25),
            name_block,
            period_block,
            ft.Container(height = 15),
            save_button,
            archive_button,
            delete_button,
            message
        ],
        spacing = 15,
        horizontal_alignment = ft.CrossAxisAlignment.STRETCH
    )

    content_container = ft.Container(
        content = content,
        width = get_content_width()
    )

    def resize_page(e):
        content_container.width = get_content_width()
        page.update()

    page.on_resize = resize_page

    page.add(content_container)

ft.run(main)