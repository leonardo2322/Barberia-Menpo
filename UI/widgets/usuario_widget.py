import flet as ft
from config.variables import background_card, color_borde, color_acento, color_texto, color_subtitulo

def usuario_widget(nombre: str = "Administrador", rol: str = "Admin", on_click=None):
    inicial = nombre[0].upper() if nombre else "A"

    return ft.Container(
        bgcolor=background_card,
        border_radius=12,
        border=ft.border.all(1, color_borde),
        padding=ft.padding.symmetric(horizontal=12, vertical=8),
        on_click=on_click,
        content=ft.Row(
            spacing=10,
            controls=[
                ft.Column(
                    spacing=0,
                    horizontal_alignment=ft.CrossAxisAlignment.END,
                    controls=[
                        ft.Text(nombre, size=13, weight="bold", color=color_texto),
                        ft.Text(rol, size=11, color=color_subtitulo),
                    ]
                ),
                ft.Container(
                    width=36,
                    height=36,
                    border_radius=18,
                    bgcolor="#1A1A00",
                    border=ft.border.all(1, color_acento),
                    alignment=ft.alignment.center,
                    content=ft.Text(inicial, color=color_acento, weight="bold", size=15),
                ),
                ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN, color=color_subtitulo, size=18),
            ]
        )
    )


def notificaciones_widget(cantidad: int = 0, on_click=None):
    return ft.Stack(
        controls=[
            ft.Container(
                width=40, height=40,
                border_radius=12,
                bgcolor=background_card,
                border=ft.border.all(1, color_borde),
                alignment=ft.alignment.center,
                on_click=on_click,
                content=ft.Icon(ft.Icons.NOTIFICATIONS_OUTLINED, color=color_texto, size=18),
            ),
            ft.Container(
                width=16, height=16,
                border_radius=8,
                bgcolor="#E53935",
                right=0, top=0,
                alignment=ft.alignment.center,
                content=ft.Text(str(cantidad), color="white", size=9, weight="bold"),
            ) if cantidad > 0 else ft.Container()
        ]
    )