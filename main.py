import flet as ft
import theme

from database.session import SessionLocal, engine, Base
from database.models import User, models
from services.habit_service import get_user_habits

from login import build_login_view
from registration import main as build_registration_view
from main_view import build_main_view
from completed import build_completed_view
from add_habit import build_add_habit_view
from archive_view import build_archive_view
from settings_view import build_settings_view
from habit_details import build_habit_details_view
from edit_habit import build_edit_habit_view

def main(page: ft.Page):
    page.title = "Habit Tracker"
    page.bgcolor = theme.BACKGROUND
    page.padding = 0

    Base.metadata.create_all(bind=engine)

    def load_active_habits():
        db = SessionLocal()
        try:
            user = db.query(User).filter(
                User.username == page.user_name
            ).first()

            if user is None:
                return []

            habits_db = get_user_habits(db, user.id)

            return [
                {
                    "id": habit.id,
                    "name": habit.title,
                    "streak": 0,
                    "period": habit.frequency_days
                }
                for habit in habits_db
                if not habit.is_archived
            ]
        finally:
            db.close()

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
            on_go_to_login=show_login,
            on_registration_success=show_home
        )

    def show_home():
        show_active()

    def show_active():
        page.clean()
        habits = load_active_habits()

        page.add(
            build_main_view(
                page=page,
                user_name=page.user_name,
                habits=habits,
                on_settings=show_settings,
                on_add_habit=show_add_habit,
                on_tab_change=show_tab,
                on_habit_click=show_habit_details
            )
        )
        page.update()

    def show_completed():
        page.clean()
        page.add(
            build_completed_view(
                page=page,
                user_name=page.user_name,
                on_tab_change=show_tab
            )
        )
        page.update()

    def show_archive():
        page.clean()
        page.add(
            build_archive_view(
                page=page,
                user_name=page.user_name,
                on_settings=show_settings,
                on_tab_change=show_tab
            )
        )
        page.update()

    def show_tab(tab_name):
        if tab_name == "Активные":
            show_active()
        elif tab_name == "Выполненные":
            show_completed()
        elif tab_name == "Архив":
            show_archive()

    def show_settings():
        page.clean()
        page.add(
            build_settings_view(
                page=page,
                user_name=page.user_name,
                on_back=show_active,
                on_logout=show_login,
                on_change_username=None
            )
        )
        page.update()

    def show_add_habit():
        page.clean()
        page.add(
            build_add_habit_view(
                page=page,
                on_back=show_active
            )
        )
        page.update()

    def show_habit_details(habit):
        page.clean()
        page.add(
            build_habit_details_view(
                page=page,
                habit=habit,
                on_back=show_active,
                on_edit=show_edit_habit
            )
        )
        page.update()

    def show_edit_habit(habit):
        page.clean()
        page.add(
            build_edit_habit_view(
                page=page,
                habit=habit,
                on_back=lambda: show_habit_details(habit),
                on_save=save_habit_changes,
                on_archive=archive_habit,
                on_delete=delete_habit
            )
        )
        page.update()

    def save_habit_changes(habit):
        show_active()

    def archive_habit(habit):
        show_archive()

    def delete_habit(habit):
        show_active()

    show_login()

ft.run(main)