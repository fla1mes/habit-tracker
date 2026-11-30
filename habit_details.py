import flet as ft
import theme

def main(page: ft.Page):
    page.title = "Привычка"
    page.bgcolor = theme.BACKGROUND
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    def get_content_width():
        if page.width:
            return min(page.width - 40, 400)
        return 400

    habit_name = "Пить воду"
    habit_period = "Ежедневно"
    streak = 7

    back_button = ft.IconButton(
        icon = ft.Icons.ARROW_BACK,
        icon_color = theme.TEXT,
        icon_size = 24,
        on_click = lambda e: print("Возврат назад")
    )

    edit_button = ft.IconButton(
        icon = ft.Icons.EDIT_OUTLINED,
        icon_color = theme.PRIMARY,
        icon_size = 22,
        on_click = lambda e: print("Открыть редактирование")
    )

    header = ft.Row(
        controls = [
            back_button,
            ft.Text(
                habit_name,
                size = theme.TITLE_SIZE,
                weight = ft.FontWeight.BOLD,
                color = theme.TEXT,
                expand = True,
                text_align = ft.TextAlign.CENTER
            ),
            edit_button
        ],
        vertical_alignment = ft.CrossAxisAlignment.CENTER
    )

    period_label = ft.Text(
        "Периодичность",
        size = theme.SUBTITLE_SIZE,
        color = theme.TEXT_SECONDARY
    )

    period_value = ft.Text(
        habit_period,
        size = theme.HEADING_SIZE,
        color = theme.TEXT,
        weight = ft.FontWeight.BOLD
    )

    streak_label = ft.Text(
        "Текущая серия",
        size = theme.SUBTITLE_SIZE,
        color = theme.TEXT_SECONDARY
    )

    streak_value = ft.Text(
        f"🔥 {streak} дней",
        size = theme.TITLE_SIZE,
        color = theme.TEXT,
        weight = ft.FontWeight.BOLD
    )

    info_card = ft.Container(
        content = ft.Column(
            controls = [
                period_label,
                period_value,
                ft.Container(height = 5),
                ft.Divider(color = theme.BORDER, height = 1),
                streak_label,
                streak_value
            ],
            spacing = 8
        ),
        bgcolor = theme.INPUT_BG,
        border_radius = theme.INPUT_RADIUS,
        padding = 18,
        width = get_content_width()
    )

    history_title = ft.Text(
        "История выполнения",
        size = theme.HEADING_SIZE,
        color = theme.TEXT,
        weight = ft.FontWeight.BOLD
    )

    days = [
        ("Понедельник", True),
        ("Вторник", True),
        ("Среда", True),
        ("Четверг", True),
        ("Пятница", True),
        ("Суббота", True),
        ("Воскресенье", False)
    ]

    history_list = ft.Column(spacing = 12)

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
                    controls = [
                        ft.Text(
                            day,
                            size = theme.TEXT_SIZE,
                            color = theme.TEXT
                        ),
                        ft.Container(expand = True),
                        ft.Text(
                            status,
                            size = theme.SMALL_TEXT_SIZE,
                            color = theme.TEXT_SECONDARY
                        ),
                        ft.Icon(
                            icon = icon,
                            color = icon_color,
                            size = 20
                        )
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER
                )
            )

    update_history()

    message = ft.Text(
        size = theme.TEXT_SIZE,
        text_align = ft.TextAlign.CENTER
    )

    def mark_completed(e):
        if not days[-1][1]:
            days[-1] = (days[-1][0], True)
            streak_value.value = f"🔥 {streak + 1} дней"
            message.value = "Привычка выполнена!"
            message.color = theme.SUCCESS
            update_history()
        else:
            message.value = "Привычка уже выполнена!"
            message.color = theme.TEXT_SECONDARY
        page.update()

    complete_button = ft.Button(
        content = "Отметить выполнение",
        height = theme.BUTTON_HEIGHT,
        bgcolor = theme.PRIMARY,
        color = theme.BACKGROUND,
        on_click = mark_completed
    )

    content = ft.Column(
        controls = [
            header,
            ft.Container(height = 20),
            info_card,
            ft.Container(height = 25),
            history_title,
            history_list,
            ft.Container(height = 20),
            complete_button,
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
        info_card.width = get_content_width()
        page.update()

    page.on_resize = resize_page

    page.add(content_container)

ft.run(main)