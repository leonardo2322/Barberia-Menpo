import flet as ft
from App.views.resizes import VistaBase
from config.barra_acciones import ContainerAccion
from config.botones_app import boton
from config.tipografia import texto
from config.variables import color_exito, color_error
from utils.dialogo import dlg_callback
from utils.tablas import DataTableManager

class RegistrarClienteView(VistaBase):
    def __init__(self, mediador):
        super().__init__(mediador)
        self._tabla = None
        self._svc = mediador._cliente_service

    def _listar(self, offset=0, limit=20):
        items = [
            (c.id, c.nombre, c.telefono, c.email or "", c.fecha_creacion)
            for c in self._svc.get_all(offset, limit)
        ]
        total = self._svc.count()
        return items, total

    def mostrar(self):
        self.m.main.controls.clear()
        self.m._limpiar_containers()
        self.m._restaurar_pickers()

        # ✅ tabla de clientes
        if self._tabla is None:
            self._tabla = DataTableManager(
                main=self.m.main,
                dlg=self.m.show_dlg,
                page=self.m.page,
                listar=self._listar
            )
            self._tabla.render_with_pagination(
                head_table="clientes",
                table_items=["id", "nombre", "telefono", "email", "fecha_creacion"],
                page_size=20,
                services={"clientes": self._svc}
            )

        # ✅ formulario inline
        form_nombre = ft.TextField(label="Nombre completo", hint_text="Ej: Carlos Martínez")
        form_telefono = ft.TextField(label="Teléfono", hint_text="+57 300 123 4567")
        form_email = ft.TextField(label="Email (opcional)", hint_text="cliente@email.com")

        def guardar(e):
            if not form_nombre.value or not form_telefono.value:
                dlg_callback(
                    self.m, e, self.m.page,
                    "Campos incompletos",
                    texto("Nombre y teléfono son obligatorios", color=color_error),
                    win_height=100,
                    icon=ft.Icons.WARNING
                )
                return
            try:
                self._svc.create(
                    nombre=form_nombre.value.strip(),
                    telefono=form_telefono.value.strip(),
                    email=form_email.value.strip() or None
                )
                form_nombre.value = ""
                form_telefono.value = ""
                form_email.value = ""
                self._tabla._load_page("clientes", page=1, page_size=20)
                dlg_callback(
                    self.m, e, self.m.page,
                    "Cliente registrado",
                    texto("Cliente agregado exitosamente", color=color_exito),
                    win_height=100,
                    icon=ft.Icons.CHECK_CIRCLE
                )
            except Exception as ex:
                dlg_callback(
                    self.m, e, self.m.page,
                    "Error",
                    texto(str(ex), color=color_error),
                    win_height=100,
                    icon=ft.Icons.ERROR
                )

        form_col = ft.Column(controls=[form_nombre, form_telefono, form_email])

        cont = ContainerAccion(
            h=80,
            botones=[
                boton("← Volver", icon=ft.Icons.ARROW_BACK, w=130,
              onclick=lambda e: self.m.volver_atras()),
                boton("Registrar Cliente", icon=ft.Icons.PERSON_ADD, w=180,
                      onclick=lambda e: dlg_callback(
                          self.m, e, self.m.page,
                          "Nuevo Cliente",
                          form_col,
                          win_height=280,
                          icon=ft.Icons.PERSON_ADD,
                          color_icon=ft.Colors.CYAN,
                          action_def=guardar
                      )),
            ],
            page=self.m.page,
            no_titulo=True
        )
        self.m.registrar_container(cont)

        self.m.main.controls.extend([
            cont.build(),
            ft.Container(height=20),
            self._tabla
        ])
        self.m.page.update()

    def on_resize(self):
        pass