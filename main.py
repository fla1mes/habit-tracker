import flet as ft
import theme

from login import build_login_view
from registration import main as build_registration_view
from main_view import build_main_view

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
            build_main_view(
                page=page,
                user_name=page.user_name,
                on_settings=show_settings,
                on_add_habit=show_add_habit,
                on_tab_change=show_tab,
                on_habit_click=show_habit_details
            )
        )

        page.update()

    # Временные обработчики до подключения остальных экранов

    def show_settings():
        print("Переход к настройкам")

    def show_add_habit():
        print("Переход к созданию привычки")

    def show_tab(tab_name):
        print(f"Выбрана вкладка: {tab_name}")

    def show_habit_details(habit):
        print(f"Выбрана привычка: {habit['name']}")

    show_login()

ft.run(main)