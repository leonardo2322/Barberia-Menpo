import flet as ft
from config.variables import background_card, color_borde, color_acento, color_texto

def acciones_rapidas(mediador=None):
    return ft.Container(
        bgcolor=background_card,
        border_radius=16,
        border=ft.border.all(1, color_borde),
        padding=ft.padding.symmetric(horizontal=20, vertical=16),
        content=ft.Column(
            spacing=16,
            controls=[
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.Icon(ft.Icons.FLASH_ON, color=color_acento, size=18),
                        ft.Text("Acciones Rápidas", size=16, weight="bold", color=color_texto)
                    ]
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_AROUND,
                    controls=[
                        _boton_accion(
                            "Nueva cita",
                            ft.Icons.CALENDAR_MONTH,
                            onclick=lambda e: mediador.manejar_accion("servicios") if mediador else None
                        ),
                        _boton_accion(
                            "Registrar cliente",
                            ft.Icons.GROUP_ADD,
                            onclick=lambda e: mediador.manejar_accion("registro_cliente") if mediador else None
                        ),
                        _boton_accion(
                            "Registrar barbero",
                            ft.Icons.CONTENT_CUT,
                            onclick=lambda e: mediador.manejar_accion("registro_barbero") if mediador else None
                        ),
                        _boton_accion(
                            "Registrar pago",
                            ft.Icons.PAID,
                            onclick=lambda e: mediador.manejar_accion("registro_pago") if mediador else None
                        ),
                    ]
                )
            ]
        )
    )

def _boton_accion(label: str, icon: ft.Icons, onclick=None):
    return ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=8,
        controls=[
            ft.Container(
                width=56,
                height=56,
                border_radius=14,
                bgcolor="#1A1A00",
                border=ft.border.all(1, "#3A3000"),
                alignment=ft.alignment.center,
                on_click=onclick,       # ✅ click en el container
                content=ft.Icon(icon, color=color_acento, size=24),
            ),
            ft.Text(
                label,
                size=11,
                color=color_texto,
                text_align=ft.TextAlign.CENTER,
                no_wrap=False,
                width=80,
            )
        ]
    )