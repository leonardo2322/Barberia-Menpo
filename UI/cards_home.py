from flet import (
    Container, Column, Row, Icon, border, MainAxisAlignment,
    Icons, alignment, BoxShadow, Offset
)
from config.variables import background_card, color_borde, color_subtitulo, color_acento, color_exito
from config.tipografia import texto

def card_structure(titulo="Citas Hoy", numero="14", comparativo="+3 vs ayer", icon=Icons.CALENDAR_MONTH):
    return Container(
        expand=True,        # ✅ ocupa espacio proporcional en el Row
        height=150,         # ✅ altura fija como en el boceto
        bgcolor=background_card,
        border_radius=16,
        padding=20,
        border=border.all(1, color_borde),
        content=Column(
            alignment=MainAxisAlignment.SPACE_BETWEEN,
            spacing=8,
            controls=[
                # ✅ fila icono + título
                Row(
                    alignment=MainAxisAlignment.START,
                    spacing=12,
                    controls=[
                        Container(
                            width=48,
                            height=48,
                            border_radius=12,
                            bgcolor="#2A2A2A",
                            border=border.all(1, "#3A3A3A"),
                            content=Icon(name=icon, color=color_acento, size=24),
                            shadow=BoxShadow(
                                spread_radius=0,
                                blur_radius=15,
                                color="#00000055",
                                offset=Offset(0, 4)
                            ),
                            alignment=alignment.center
                        ),
                        texto(titulo, tipo="subtitulo", tamaño=13, color=color_subtitulo),
                    ]
                ),
                # número grande
                texto(numero, tipo="titulo", tamaño=32, color=color_acento),
                # comparativo
                texto(comparativo, tipo="cuerpo", tamaño=11, color=color_exito)
            ]
        )
    )