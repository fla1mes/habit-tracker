import flet as ft
import theme

from login import build_login_view
from registration import main as build_registration_view

def main(page: ft.Page):
    page.title = "Habit Tracker"
    page.bgcolor = theme.BACKGROUND
    page.padding = 0

    def show_login():
        page.clean()
        page.add(
            build_login_view(
                page,
                on_login_success=show_home,
                on_go_to_register=show_registration
            )
        )
        page.update()

    def show_registration():
        page.clean()
        build_registration_view(
            page,
            on_go_to_login=show_login
        )

    def show_home():
        page.clean()
        page.add(
            ft.Container(
                content=ft.Text(
                    f"Добро пожаловать, {page.user_name}!",
                    size=theme.TITLE_SIZE,
                    color=theme.TEXT
                ),
                expand=True,
                alignment=ft.Alignment.CENTER,
                bgcolor=theme.BACKGROUND
            )
        )
        page.update()

    show_login()

ft.run(main)