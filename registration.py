from database.session import SessionLocal
from services.auth_service import register_user, UserAlreadyExistsError
import flet as ft
import theme

def main(page: ft.Page, on_go_to_login, on_registration_success):
    page.title = "Habit Tracker"
    page.bgcolor = theme.BACKGROUND
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO

    def get_card_width():
        if page.width:
            return min(page.width - 32, 400)
        return 400

    login_field = ft.TextField(
        label = "Логин",
        width = theme.INPUT_WIDTH,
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

    password_field = ft.TextField(
        label = "Пароль",
        password = True,
        can_reveal_password = True,
        width = theme.INPUT_WIDTH,
        height = theme.INPUT_HEIGHT,
        bgcolor = theme.INPUT_BG,
        border=ft.OutlineInputBorder(
            border_radius=theme.INPUT_RADIUS,
            side=ft.BorderSide(
                color=theme.BORDER,
                width=theme.INPUT_BORDER_WIDTH
            )
        ),
        text_size = theme.TEXT_SIZE
    )

    confirm_password_field = ft.TextField(
        label = "Повторите пароль",
        password=True,
        can_reveal_password=True,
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
        text_size=theme.TEXT_SIZE
    )

    message = ft.Text(
        size = theme.TEXT_SIZE,
        text_align = ft.TextAlign.CENTER
    )

    def register(e):
        username = login_field.value.strip()
        password = password_field.value
        confirm_password = confirm_password_field.value

        if (
            not username
            or not password
            or not confirm_password
        ):
            message.value = "Заполните все поля!"
            message.color = theme.DANGER

        elif password != confirm_password:
             message.value = "Пароли не совпадают!"
             message.color = theme.DANGER

        else:
            db = SessionLocal()

            try:
                user = register_user(db, username, password)
                page.user_name = user.username
                registration_successful = True

            except UserAlreadyExistsError:
                message.value = "Такой логин уже занят!"
                message.color = theme.DANGER
                registration_successful = False

            except Exception as error:
                message.value = "Ошибка регистрации!"
                message.color = theme.DANGER
                print(error)
                registration_successful = False

            finally:
                db.close()

            if registration_successful:
                on_registration_success()
                return

        page.update()

    register_button = ft.Button(
        content="Зарегистрироваться",
        width=theme.BUTTON_WIDTH,
        height=theme.BUTTON_HEIGHT,
        bgcolor=theme.PRIMARY,
        color=theme.BACKGROUND,
        on_click=register
    )

    login_link = ft.TextButton(
        content="Войти",
        on_click=lambda e: on_go_to_login(),
        style = ft.ButtonStyle(
            color = theme.PRIMARY,
            padding = ft.Padding.symmetric(
                horizontal = 5,
                vertical = 0,
            ),
        ),
    )


    registration_card = ft.Container(
        content = ft.Column(
            controls = [
                ft.Container(
                    content = ft.Text(
                        "Создать аккаунт",
                        size = theme.TITLE_SIZE,
                        weight = ft.FontWeight.BOLD,
                        color = theme.TEXT,
                        text_align = ft.TextAlign.CENTER
                    ),
                    alignment = ft.Alignment.CENTER
                ),

                ft.Container(
                    ft.Text(
                        "Заполните данные для регистрации",
                        size = theme.SUBTITLE_SIZE,
                        color = theme.TEXT_SECONDARY,
                        text_align = ft.TextAlign.CENTER
                    ),
                    alignment = ft.Alignment.CENTER
                ),

                login_field,
                password_field,
                confirm_password_field,
                register_button,
                message,

                ft.Row(
                    controls = [
                        ft.Text(
                            "Уже есть аккаунт?",
                            size = theme.TEXT_SIZE,
                            color = theme.TEXT_SECONDARY
                        ),
                        login_link
                    ],
                    alignment = ft.MainAxisAlignment.CENTER,
                    wrap = True
                )
            ],
            spacing = 15,
            horizontal_alignment = ft.CrossAxisAlignment.STRETCH
        ),
        width = 400,
        padding = 30,
        bgcolor = theme.BACKGROUND,
        border = ft.Border.all(1, theme.BORDER),
        border_radius = 20
    )

    def resize_page(e):
        registration_card.width = get_card_width()
        page.update()

    page.on_resize = resize_page

    page.add(registration_card)

