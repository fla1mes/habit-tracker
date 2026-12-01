import flet as ft
import theme


def build_settings_view(page: ft.Page, user_name: str, on_back, on_change_password, on_change_username, on_logout,
                        on_clear_period_change):
    current_period = "30 дней"

    header = ft.Row(
        controls=[
            ft.IconButton(
                icon=ft.Icons.ARROW_BACK,
                icon_color=theme.TEXT,
                icon_size=22,
                on_click=lambda e: on_back()
            ),
            ft.Text(
                "Настройки",
                size=theme.TITLE_SIZE,
                weight=ft.FontWeight.BOLD,
                color=theme.TEXT,
                font_family=theme.FONT
            ),
        ],
        alignment=ft.MainAxisAlignment.START,
        spacing=10,
    )

    def create_card(label, value, on_click=None, show_arrow=True):
        controls = [
            ft.Column(
                controls=[
                    ft.Text(
                        label,
                        size=theme.SMALL_TEXT_SIZE,
                        color=theme.TEXT_SECONDARY,
                        font_family=theme.FONT
                    ),
                    ft.Text(
                        value,
                        size=theme.TEXT_SIZE,
                        color=theme.TEXT,
                        font_family=theme.FONT
                    ),
                ],
                spacing=2,
                expand=True,
            ),
        ]
        if show_arrow:
            controls.append(
                ft.Icon(
                    ft.Icons.ARROW_FORWARD_IOS,
                    color=theme.TEXT_SECONDARY,
                    size=16
                )
            )

        card = ft.Container(
            content=ft.Row(
                controls=controls,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            bgcolor=theme.INPUT_BG,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=theme.INPUT_RADIUS,
            padding=12,
        )
        if on_click:
            card.on_click = lambda e: on_click()
        return card

    username_card = create_card(
        label="Имя пользователя",
        value=user_name,
        on_click=on_change_username,
        show_arrow=False
    )

    account_label = ft.Text(
        "Аккаунт",
        size=theme.SMALL_TEXT_SIZE,
        color=theme.TEXT_SECONDARY,
        font_family=theme.FONT
    )

    password_card = create_card(
        label="Сменить пароль",
        value="",
        on_click=on_change_password,
        show_arrow=True
    )

    data_label = ft.Text(
        "Данные",
        size=theme.SMALL_TEXT_SIZE,
        color=theme.TEXT_SECONDARY,
        font_family=theme.FONT
    )

    period_label = ft.Text(
        "Период очистки",
        size=theme.SMALL_TEXT_SIZE,
        color=theme.TEXT_SECONDARY,
        font_family=theme.FONT
    )

    period_options = ["7 дней", "30 дней", "90 дней", "Никогда"]

    period_dropdown = ft.Dropdown(
        options=[ft.dropdown.Option(p) for p in period_options],
        value=current_period,
        width=theme.INPUT_WIDTH,
        bgcolor=theme.INPUT_BG,
        border=ft.OutlineInputBorder(
            border_radius=theme.INPUT_RADIUS,
            side=ft.BorderSide(theme.INPUT_BORDER_WIDTH, theme.BORDER),
        ),
        text_size=theme.TEXT_SIZE,
        on_select=lambda e: on_clear_period_change(e.control.value),
    )

    logout_button = ft.Row(
        controls=[
            ft.OutlinedButton(
                content="Выйти",
                style=ft.ButtonStyle(
                    color=theme.DANGER,
                    side=ft.BorderSide(1, theme.DANGER),
                    shape=ft.RoundedRectangleBorder(radius=25),
                ),
                on_click=lambda e: on_logout(),
                expand=True,
                height=theme.BUTTON_HEIGHT,
            )
        ],
        alignment=ft.MainAxisAlignment.CENTER,
    )

    content = ft.Column(
        controls=[
            header,
            ft.Container(height=20),
            username_card,
            ft.Container(height=20),
            account_label,
            ft.Container(height=8),
            password_card,
            ft.Container(height=20),
            data_label,
            ft.Container(height=8),
            period_label,
            ft.Container(height=4),
            period_dropdown,
            ft.Container(height=20),
            logout_button,
        ],
        spacing=0,
        expand=True,
        horizontal_alignment=ft.CrossAxisAlignment.START,
    )

    return ft.Container(
        content=content,
        expand=True,
        bgcolor=theme.BACKGROUND,
        padding=20,
    )