import flet as ft
from flet import Column, TextField, MainAxisAlignment, CrossAxisAlignment, Image, ImageFit, Page, Container
from utils.recursos import get_resource_path
from utils.dialogo import dlg_callback
from config.botones_app import boton
from config.variables import color_error, color_acento, color_borde
from db.init_db import get_session
from models.model import Usuario
from sqlmodel import select
from utils.security import verify_password

img_path = get_resource_path("img/logo.jpg")

class UI_iniciar_sesion:
    def __init__(self, page: Page, dlg, **kwargs):
        super().__init__(**kwargs)
        self.page = page
        self.show_dlg = dlg
        self.func_dlg = dlg_callback
        
        self.nombre = TextField(
            label="Usuario",
            hint_text="Nombre de usuario",
            width=350,
            border_color=color_borde,
            focused_border_color=color_acento,
            on_submit=self.iniciar_sesion  # ✅ Activa el inicio de sesión al presionar Enter
        )
        self.contraseña = TextField(
            label="Contraseña",
            hint_text="Contraseña de acceso",
            password=True,
            can_reveal_password=True,
            width=350,
            border_color=color_borde,
            focused_border_color=color_acento,
            on_submit=self.iniciar_sesion  # ✅ Activa el inicio de sesión al presionar Enter
        )
        self.txt_error = ft.Text("", color=color_error, size=12, weight="bold")
        self.logo = Image(src=img_path, width=180, height=180, fit=ImageFit.CONTAIN)

    def build(self):
        """Construye la UI para la pantalla de inicio de sesión."""
        return Container(
            expand=True,
            alignment=ft.alignment.center,
            content=Column(
                controls=[
                    self.logo,
                    ft.Text("Barbería Menpo — Sistema de Gestión", size=20, weight="bold", color=color_acento),
                    Container(height=10),
                    self.nombre,
                    self.contraseña,
                    self.txt_error,
                    Container(height=15),
                    boton("Iniciar Sesión", icon="login", onclick=self.iniciar_sesion, w=350),
                ],
                scroll=ft.ScrollMode.AUTO,
                alignment=MainAxisAlignment.CENTER,
                horizontal_alignment=CrossAxisAlignment.CENTER
            )
        )

    def iniciar_sesion(self, e):
        user_val = self.nombre.value.strip() if self.nombre.value else ""
        pass_val = self.contraseña.value.strip() if self.contraseña.value else ""

        if not user_val or not pass_val:
            self.txt_error.value = "⚠️ Por favor ingrese usuario y contraseña"
            self.page.update()
            return

        self.txt_error.value = ""
        self.page.update()

        try:
            with get_session() as session:
                statement = select(Usuario).where(Usuario.nombre == user_val)
                usuario_db = session.exec(statement).first()

                if not usuario_db:
                    self.txt_error.value = "❌ Usuario o contraseña incorrectos"
                    self.page.update()
                    return

                if not verify_password(pass_val, usuario_db.contraseña):
                    self.txt_error.value = "❌ Usuario o contraseña incorrectos"
                    self.page.update()
                    return

                # ✅ Login Exitoso
                self.page.session.set("user_nombre", usuario_db.nombre)
                self.page.session.set("user_rol", getattr(usuario_db, "rol", "admin"))
                
                self.page.views.clear()
                self.page.go("/Inicio")

        except Exception as ex:
            self.txt_error.value = f"❌ Error al iniciar sesión: {ex}"
            self.page.update()