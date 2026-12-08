import flet as ft
import theme
from database.session import SessionLocal
from services.auth_service import change_password, update_clear_period
from database.models import User


def build_settings_view(page: ft.Page, user_name: str, on_back, on_logout, on_change_username):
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

    #Вспомогательная функция для карточки
    def create_card(label, value, on_click=None, show_arrow=True):
        controls = [
            ft.Column(
                controls=[
                    ft.Text(label, size=theme.SMALL_TEXT_SIZE, color=theme.TEXT_SECONDARY, font_family=theme.FONT),
                    ft.Text(value, size=theme.TEXT_SIZE, color=theme.TEXT, font_family=theme.FONT),
                ],
                spacing=2,
                expand=True,
            ),
        ]
        if show_arrow:
            controls.append(ft.Icon(ft.Icons.ARROW_FORWARD_IOS, color=theme.TEXT_SECONDARY, size=16))

        card = ft.Container(
            content=ft.Row(controls=controls, alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                           vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=theme.INPUT_BG,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=theme.INPUT_RADIUS,
            padding=12,
        )
        if on_click:
            card.on_click = lambda e: on_click()
        return card

    #Карточки
    username_card = create_card(
        label="Имя пользователя",
        value=user_name,
        on_click=on_change_username,
        show_arrow=False
    )

    account_label = ft.Text("Аккаунт", size=theme.SMALL_TEXT_SIZE, color=theme.TEXT_SECONDARY, font_family=theme.FONT)

    #Смена пароля (диалог)
    def open_change_password_dialog(e):
        old_pass = ft.TextField(label="Текущий пароль", password=True, width=300, bgcolor=theme.INPUT_BG)
        new_pass = ft.TextField(label="Новый пароль", password=True, width=300, bgcolor=theme.INPUT_BG)
        error_text = ft.Text("", color=theme.DANGER, size=theme.SMALL_TEXT_SIZE)

        def save_new_password(ev):
            db = SessionLocal()
            try:
                user = db.query(User).filter(User.username == user_name).first()
                if user:
                    try:
                        change_password(db, user.id, old_pass.value, new_pass.value)
                        page.pop_dialog()
                        page.update()
                    except Exception as ex:
                        error_text.value = str(ex)
                        page.update()
            finally:
                db.close()

        dialog = ft.AlertDialog(
            title=ft.Text("Смена пароля"),
            content=ft.Column([old_pass, new_pass, error_text], tight=True, spacing=10),
            actions=[
                ft.TextButton("Отмена", on_click=lambda ev: page.pop_dialog()),
                ft.TextButton("Сохранить", on_click=save_new_password),
            ],
        )
        page.show_dialog(dialog)
        page.update()

    password_card = create_card(
        label="Сменить пароль",
        value="",
        on_click=lambda: open_change_password_dialog(None),
        show_arrow=True
    )

    #Данные
    data_label = ft.Text("Данные", size=theme.SMALL_TEXT_SIZE, color=theme.TEXT_SECONDARY, font_family=theme.FONT)
    period_label = ft.Text("Период очистки", size=theme.SMALL_TEXT_SIZE, color=theme.TEXT_SECONDARY,font_family=theme.FONT)

    #Сохранение периода в БД
    def save_period(period_str):
        days = 0 if period_str == "Никогда" else int(period_str.split()[0])
        db = SessionLocal()
        try:
            user = db.query(User).filter(User.username == user_name).first()
            if user:
                update_clear_period(db, user.id, days)
        finally:
            db.close()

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
        on_select=lambda e: save_period(e.control.value),
    )

    #Кнопка "Выйти"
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

    #Сборка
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