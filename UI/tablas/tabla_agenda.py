import flet as ft
from config.variables import background_card, color_borde, color_acento, color_texto
from typing import List, Tuple

def tabla_mostrarios(
    datos: List[Tuple] = [],
    titulo: str = "",
    icono_cabecera: ft.Icons = ft.Icons.CALENDAR_MONTH,
    titulo_boton_cabecera: str = "Ver calendario",
    fila=callable,
    altura: int = None,
    expands: bool = False
) -> ft.Container:

    return ft.Container(
        bgcolor=background_card,
        border_radius=16,
        border=ft.border.all(1, color_borde),
        padding=ft.padding.all(12),  # ✅ reducir de 16 a 12
        expand=expands,
        height=altura,
        content=ft.Column(
            spacing=0,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            controls=[
                # HEADER
                ft.Container(
                    padding=ft.padding.only(bottom=8),  # ✅ reducir
                    border=ft.border.only(
                        bottom=ft.border.BorderSide(1, color_borde)
                    ),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=6,
                                controls=[
                                    ft.Icon(icono_cabecera, color=color_acento, size=16),  # ✅ reducir
                                    ft.Text(
                                        titulo or "Agenda de Hoy",
                                        size=14,        # ✅ reducir de 16 a 14
                                        weight="bold",
                                        color=color_texto
                                    )
                                ]
                            ),
                            ft.TextButton(
                                titulo_boton_cabecera,
                                style=ft.ButtonStyle(
                                    color=color_acento,
                                    padding=ft.padding.all(4),  # ✅ botón más compacto
                                )
                            )
                        ]
                    )
                ),
                ft.Container(height=4),  # ✅ reducir de 8 a 4
                *(fila(*cita) for cita in (datos or [])),
                ft.Container(height=4),  # ✅ reducir de 8 a 4
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.TextButton(
                            "Ver más",  # ✅ texto más corto
                            style=ft.ButtonStyle(color=color_acento)
                        )
                    ]
                )
            ]
        )
    )