from flet import alignment, ElevatedButton,  ButtonStyle, Icon, RoundedRectangleBorder, Text, TextAlign, padding, Icons,Container,border,Column, CrossAxisAlignment,MainAxisAlignment
from typing import Callable, Any
from config.variables import color_acento, color_acento_hover, color_texto, background_secundario, color_borde

def boton(texto: str, w: int = 150, h: int = 40, onclick=None, icon=None, disabled: bool = False):
    return ElevatedButton(
        texto,
        disabled=disabled,
        bgcolor=color_acento,            # ✅ dorado
        color="#111111",                 # ✅ texto negro sobre dorado
        width=w,
        height=h,
        style=ButtonStyle(
            shape=RoundedRectangleBorder(radius=8),
            padding=padding.symmetric(horizontal=16, vertical=10),
            overlay_color=color_acento_hover,  # ✅ hover más oscuro
        ),
        icon=icon if icon is None else Icons(icon),
        icon_color="#111111",            # ✅ icono negro sobre dorado
        on_click=onclick
    )


def boton_rapido(
    titulo,
    icono,
    onclick=None
):

    return Container(

        width=180,
        height=130,
        
        bgcolor=background_secundario,

        border_radius=18,

        border=border.all(
            1,
            color_borde
        ),

        ink=True,

        padding=20,

        on_click=onclick,

        content=Column(

            alignment=MainAxisAlignment.CENTER,
            horizontal_alignment=CrossAxisAlignment.CENTER,

            spacing=15,

            controls=[

                # ICONO CIRCULAR
                Container(

                    width=55,
                    height=55,

                    border_radius=100,

                    bgcolor="#2A2A2A",

                    alignment=alignment.center,

                    content=Icon(
                        icono,
                        color=color_acento,
                        size=28
                    )
                ),

                # TEXTO
                Text(
                    titulo,
                    color=color_texto,
                    size=15,
                    weight="bold",
                    text_align=TextAlign.CENTER
                )
            ]
        )
    )

