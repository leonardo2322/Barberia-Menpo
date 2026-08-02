import flet as ft
from config.variables import (
    color_borde, color_acento, color_exito,
    color_texto, color_subtitulo, color_error, color_info
)

def fila_cita(hora, cliente, telefono, servicio, barbero, estado="Confirmada"):
    color_estado = {
        "Confirmada": color_exito,
        "Pendiente": color_info,
        "Cancelada": color_error,
        "Finalizada": color_subtitulo
    }.get(estado, color_info)

    return ft.Container(
        padding=ft.padding.symmetric(horizontal=4, vertical=6),  # ✅ muy compacto
        border=ft.border.only(
            bottom=ft.border.BorderSide(0.5, color_borde)
        ),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                # HORA
                ft.Text(
                    hora,
                    color=color_acento,
                    size=11,            # ✅ reducir
                    weight="bold",
                    width=70,           # ✅ reducir de 120 a 70
                ),
                # CLIENTE
                ft.Column(
                    spacing=1,
                    width=130,          # ✅ reducir de 220 a 130
                    controls=[
                        ft.Text(cliente, color=color_texto, size=11, weight="bold"),
                        ft.Text(telefono, color=color_subtitulo, size=10)
                    ]
                ),
                # SERVICIO
                ft.Text(
                    servicio,
                    color=color_texto,
                    size=11,
                    width=110,          # ✅ reducir de 180 a 110
                ),
                # BARBERO
                ft.Row(
                    width=110,          # ✅ reducir de 180 a 110
                    spacing=4,
                    controls=[
                        ft.CircleAvatar(
                            bgcolor="#2A2A2A",
                            radius=12,          # ✅ reducir de 18 a 12
                            content=ft.Text(
                                barbero[0],
                                color=color_acento,
                                size=10
                            )
                        ),
                        ft.Text(barbero, color=color_texto, size=11)
                    ]
                ),
                # ESTADO
                ft.Container(
                    alignment=ft.alignment.center,
                    bgcolor=ft.Colors.with_opacity(0.15, color_estado),
                    width=75,           # ✅ reducir de 100 a 75
                    padding=ft.padding.symmetric(horizontal=6, vertical=3),
                    border_radius=6,
                    content=ft.Text(
                        estado,
                        color=color_estado,
                        size=10,        # ✅ reducir
                        weight="bold"
                    )
                )
            ]
        )
    )


def fila_actividad(tiempo, titulo, descripcion):
    return ft.Container(
        padding=ft.padding.symmetric(horizontal=4, vertical=8),  # ✅ compacto
        border=ft.border.only(
            bottom=ft.border.BorderSide(0.5, color_borde)
        ),
        content=ft.Row(
            spacing=10,
            controls=[
                # TIEMPO
                ft.Text(
                    tiempo,
                    color=color_acento,
                    size=10,
                    weight="bold",
                    width=65,           # ✅ reducir
                ),
                # TITULO + DESCRIPCION
                ft.Column(
                    spacing=1,
                    expand=True,        # ✅ ocupa el resto del ancho
                    controls=[
                        ft.Text(titulo, color=color_texto, size=11, weight="bold"),
                        ft.Text(descripcion, color=color_subtitulo, size=10)
                    ]
                ),
            ]
        )
    )