from flet import Container, Row, MainAxisAlignment, border, padding, ScrollMode
from config.tipografia import texto
from config.variables import color_borde, background_secundario

class ContainerAccion:
    def __init__(self, h=80, botones=[], page=None, no_titulo=False):
        self.page = page
        self.h = h
        self.botones = botones
        self.no_titulo = no_titulo
        self._container = None

    def build(self):
        row_botones = Row(
            controls=self.botones,
            spacing=10,
            alignment=MainAxisAlignment.START,
            wrap=True,  # ✅ Permite que los botones se adapten en múltiples líneas si el espacio es reducido
            scroll=ScrollMode.AUTO
        )

        if self.no_titulo:
            controles = [row_botones]
        else:
            controles = [
                texto("Acciones", "titulo"),
                row_botones
            ]

        self._container = Container(
            expand=True,
            padding=padding.symmetric(horizontal=16, vertical=10),
            border=border.only(bottom=border.BorderSide(1, color_borde)),
            bgcolor=background_secundario,
            content=Row(
                alignment=MainAxisAlignment.SPACE_BETWEEN,
                spacing=16,
                controls=controles
            )
        )
        return self._container

    def on_resize(self):
        if self._container and self._container.page:
            try:
                self._container.update()
            except Exception:
                pass