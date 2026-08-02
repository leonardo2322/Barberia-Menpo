from flet import Text, TextAlign, FontWeight
from config.variables import color_texto, color_acento, color_subtitulo

def texto(text,tipo = "cuerpo",tamaño=None, weight=None,color=None):
    if tipo == "cuerpo":
        return Text(
            value=str(text),
            size=14 if tamaño is None else tamaño,
            color=color_texto if color is None else color,
            font_family="Roboto",
            text_align=TextAlign.CENTER,
            weight=FontWeight.W_400 if weight is None else weight

        )
    elif tipo == "titulo":
        return Text(
            value=str(text),
            size=18 if tamaño is None else tamaño,
            color=color_acento if color is None else color,
            font_family="Inter",
            text_align=TextAlign.CENTER,
            weight=FontWeight.W_700 if weight is None else weight
        )
    elif tipo == "subtitulo":
        return Text(
            value=str(text),
            size=16 if tamaño is None else tamaño,
            color=color_subtitulo if color is None else color,
            font_family="Inter",
            text_align=TextAlign.CENTER,
            weight=FontWeight.W_500 if weight is None else weight
        )
    else:
        return Text(
                    value=str(text),
                    size=14 if tamaño is None else tamaño,
                    color=color_texto if color is None else color,
                    font_family="JetBrains Mono",
                    text_align=TextAlign.CENTER,
                    weight=FontWeight.W_400 if weight is None else weight
                )

      