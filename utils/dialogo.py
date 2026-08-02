import flet as ft
from typing import Callable

def dlg_callback(
    self, e, page: ft.Page, title: str, content: ft.Control,
    icon: str = None, color_icon: str = None, action_def: Callable = None,
    btn_ok: str = None, btn_cancel: str = None, icon_btn=None,
    win_height=None, btn_data=None, disabled_btn=None,
    type_func=False, title_color: str = "white"
):
    instance_dlg = Dialog
    try:
        # ✅ dict en vez de tupla — el orden ya no importa
        data = {
            "page": page,
            "title": title,
            "content": content,
            "icon": icon,
            "color_icon": color_icon,
            "action_def": action_def,
            "btn_ok": btn_ok,
            "btn_cancel": btn_cancel,
            "icon_btn": icon_btn,
            "win_height": win_height,
            "btn_data": btn_data,
            "disabled_btn": disabled_btn,
            "type_func": type_func,
            "title_color": title_color
        }
        self.show_dlg(e, data, instance_dlg)
    except Exception as e:
        print("el error es: ", str(e))


class Dialog:
    def __init__(
        self, page: ft.Page, title: str = "titulo", content_text=None,
        icon: ft.Icons = ft.Icons.INFO, color_icon: str = "#80DAEB",
        action_def=None, btn_icon: ft.Icons = None, btn_ok: str = None,
        btn_cancel: str = None, win_height=None, btn_data=None,
        disabled_btn=None, type_func=False, title_color: str = "white",
        *args, **kwargs
    ):
        self.page = page
        self.title = title
        self.content_text = content_text
        self.dialog = None
        self.icon = icon
        self.color = color_icon
        self.action_def = action_def
        self.name_btn_ok = btn_ok
        self.btn_name_cancel = btn_cancel
        self.btn_icon = btn_icon
        self.win_height = win_height
        self.btn_data = btn_data
        self.disabled_btn = disabled_btn
        self.type_func = type_func
        self.title_color = title_color

    @classmethod
    def from_data(cls, data: dict):  # ✅ ahora recibe dict
        return cls(
            page=data["page"],
            title=data["title"],
            content_text=data["content"],
            icon=data["icon"],
            color_icon=data["color_icon"],
            action_def=data["action_def"],
            btn_ok=data["btn_ok"],
            btn_cancel=data["btn_cancel"],
            btn_icon=data["icon_btn"],
            win_height=data["win_height"],
            btn_data=data["btn_data"],
            disabled_btn=data["disabled_btn"],
            type_func=data["type_func"],
            title_color=data["title_color"]
        )
    


    def handle_close(self, e):
        if self.dialog:
            self.content_text = None
            self.page.close(self.dialog)

    def build(self):
        if self.dialog:
            self.page.close(self.dialog)

        # ✅ botón aceptar con estilo
        self.boton_aceptar = ft.ElevatedButton(
            text="Aceptar" if self.name_btn_ok is None else self.name_btn_ok,
            data=self.btn_data,
            icon=ft.Icons.SAVE if self.btn_icon is None else self.btn_icon,
            disabled=self.disabled_btn if self.disabled_btn is not None else False,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.BLUE_700,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.padding.symmetric(horizontal=20, vertical=12),
                elevation=3,
            ),
            on_click=(
                self.set_handle_yes_async if self.action_def and self.type_func
                else self.set_handle_yes if self.action_def and not self.type_func
                else self.handle_close
            ),
        )

        # ✅ botón cancelar con estilo
        btn_cancelar = ft.ElevatedButton(
            text="Cancelar" if self.btn_name_cancel is None else self.btn_name_cancel,
            icon=ft.Icons.CLOSE,
            style=ft.ButtonStyle(
                bgcolor=ft.Colors.RED_700,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=ft.padding.symmetric(horizontal=20, vertical=12),
                elevation=3,
            ),
            on_click=self.handle_close,
        )

        # ✅ icono con fondo circular
        icono = ft.Container(
            content=ft.Icon(self.icon, size=36, color=self.color),
            bgcolor=ft.Colors.with_opacity(0.15, self.color or "#80DAEB"),
            border_radius=50,
            padding=ft.padding.all(12),
            alignment=ft.alignment.center,
        )

        # ✅ título centrado con separador
        encabezado = ft.Column(
            controls=[
                icono,
                ft.Container(height=8),
                ft.Text(
                    self.title,
                    color=self.title_color,
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Divider(color=ft.Colors.with_opacity(0.2, "white"), height=1),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=4,
        )

        # ✅ contenido scrollable si es muy largo
        contenido = ft.Column(
            controls=[
                encabezado,
                ft.Container(
                    content=self.content_text if self.content_text is not None else ft.Text(""),
                    padding=ft.padding.symmetric(horizontal=10, vertical=8),
                ),
            ],
            width=420,
            height=self.win_height if self.win_height is not None else None,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,  # ✅ scroll si el contenido es largo
            spacing=8,
        )

        self.dialog = ft.AlertDialog(
            modal=True,
            adaptive=True,
            bgcolor="#1E2A3A",               # ✅ azul oscuro más profundo
            shadow_color=ft.Colors.BLACK54,
            content=contenido,
            actions=[
                ft.Row(
                    controls=[self.boton_aceptar, btn_cancelar],
                    alignment=ft.MainAxisAlignment.CENTER,  # ✅ botones centrados
                    spacing=16,
                )
            ],
            actions_padding=ft.padding.only(bottom=16, left=16, right=16),
            shape=ft.RoundedRectangleBorder(radius=16),  # ✅ bordes redondeados
        )
        return self.dialog

    def set_handle_yes(self, e):
        if self.action_def:
            if self.dialog and self.page:
                try:
                    self.page.close(self.dialog)
                    self.page.update()
                except Exception:
                    pass
            self.action_def(e)

    async def set_handle_yes_async(self, e):
        if self.action_def:
            if self.dialog and self.page:
                try:
                    self.page.close(self.dialog)
                    self.page.update()
                except Exception:
                    pass
            await self.action_def(e)