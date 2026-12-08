import flet as ft
import theme

from database.session import SessionLocal
from database.models import User
from services.habit_service import (
    get_habit_by_id,
    update_habit_title,
    archive_habit as archive_habit_service,
    delete_habit as delete_habit_service
)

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

    user_name = page.user_name
    habit_id = habit.get("id") if isinstance(habit, dict) else getattr(habit, "id", None)

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == user_name).first()

        if user is None:
            raise ValueError("Пользователь не найден")

        if habit_id is None:
            raise ValueError("Не передан ID привычки")

        user_id = user.id
        db_habit = get_habit_by_id(db, habit_id, user_id)

        initial_name = db_habit.title
        initial_period = db_habit.frequency_days

    except Exception as error:
        initial_name = habit.get("name", "") if isinstance(habit, dict) else ""
        initial_period = 1
        print("Ошибка загрузки привычки:", error)
        user_id = None
    finally:
        db.close()

    period_values = {
        "daily": 1,
        "weekly": 7,
        "monthly": 30
    }

    period_names = {
        1: "daily",
        7: "weekly",
        30: "monthly"
    }

    period_labels = {
        "daily": "Ежедневно",
        "weekly": "Еженедельно",
        "monthly": "Ежемесячно"
    }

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
        value=initial_name,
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
        value=period_names.get(initial_period, "daily"),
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

        if user_id is None:
            message.value = "Не удалось определить пользователя"
            message.color = theme.DANGER
            page.update()
            return

        db = SessionLocal()
        try:
            update_habit_title(db, habit_id, user_id, name)
            db_habit = get_habit_by_id(db, habit_id, user_id)
            db_habit.frequency_days = period_values[period]
            db.commit()

            habit["name"] = name
            habit["period"] = period_labels[period]

            message.value = "Изменения сохранены!"
            message.color = theme.SUCCESS
            on_save(habit)

        except Exception as error:
            db.rollback()
            message.value = "Не удалось сохранить изменения"
            message.color = theme.DANGER
            print("Ошибка сохранения:", error)
        finally:
            db.close()

        page.update()

    def archive_habit(e):
        if user_id is None:
            message.value = "Не удалось определить пользователя"
            message.color = theme.DANGER
            page.update()
            return

        def confirm_archive(e):
            db = SessionLocal()
            try:
                archive_habit_service(db, habit_id, user_id)
                db.commit()
                page.pop_dialog()
                on_archive(habit)
            except Exception as error:
                db.rollback()
                message.value = "Не удалось переместить привычку"
                message.color = theme.DANGER
                print("Ошибка архивирования:", error)
                page.pop_dialog()
                page.update()
            finally:
                db.close()

        def cancel_archive(e):
            page.pop_dialog()
            page.update()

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
                        on_click=cancel_archive
                    ),
                    ft.TextButton(
                        "Переместить",
                        on_click=confirm_archive
                    )
                ]
            )
        )

    def delete_habit(e):
        if user_id is None:
            message.value = "Не удалось определить пользователя"
            message.color = theme.DANGER
            page.update()
            return

        def confirm_delete(e):
            db = SessionLocal()
            try:
                delete_habit_service(db, habit_id, user_id)
                db.commit()
                page.pop_dialog()
                on_delete(habit)
            except Exception as error:
                db.rollback()
                message.value = "Не удалось удалить привычку"
                message.color = theme.DANGER
                print("Ошибка удаления:", error)
                page.pop_dialog()
                page.update()
            finally:
                db.close()

        def cancel_delete(e):
            page.pop_dialog()
            page.update()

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
                        on_click=cancel_delete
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