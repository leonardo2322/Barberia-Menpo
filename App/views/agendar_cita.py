import flet as ft
import traceback
from datetime import datetime
from App.views.resizes import VistaBase
from config.barra_acciones import ContainerAccion
from config.botones_app import boton
from config.tipografia import texto
from config.variables import color_exito, color_error, color_acento, background_card, color_borde, color_texto
from utils.dialogo import dlg_callback
from utils.tablas import DataTableManager

class AgendarCitaView(VistaBase):
    def __init__(self, mediador):
        super().__init__(mediador)
        self._tabla = None
        self._svc_cita = mediador._cita_service
        self._svc_cliente = mediador._cliente_service
        self._svc_barbero = mediador._barbero_service
        self._svc_servicio = mediador._servicio_service
        self._fecha_seleccionada = None
        self._hora_seleccionada = None

    def _listar(self, offset=0, limit=20):
        items = [
            (
                r[0],
                r[7],
                r[8],
                r[9],
                r[4].strftime("%d/%m/%Y %I:%M %p"),
                r[5],
            )
            for r in self._svc_cita.get_all(offset, limit)
        ]
        total = self._svc_cita.count()
        return items, total

    def mostrar(self):
        self.m.main.controls.clear()
        self.m._limpiar_containers()
        self.m._restaurar_pickers()
        self._fecha_seleccionada = None
        self._hora_seleccionada = None

        if self._tabla is None:
            self._tabla = DataTableManager(
                main=self.m.main,
                dlg=self.m.show_dlg,
                page=self.m.page,
                listar=self._listar,
                permitir_editar=True
            )
            self._tabla.render_with_pagination(
                head_table="citas",
                table_items=["id", "cliente", "barbero", "servicio", "fecha_hora", "estado"],
                page_size=20,
                services={"citas": self._svc_cita}
            )
        else:
            self._tabla._load_page("citas", page=1, page_size=20)

        clientes = self._svc_cliente.get_all(offset=0, limit=100)
        barberos = self._svc_barbero.get_all(offset=0, limit=100)
        servicios = self._svc_servicio.get_all(offset=0, limit=100)

        dd_cliente = ft.Dropdown(
            label="Cliente",
            options=[ft.dropdown.Option(key=str(c.id), text=c.nombre) for c in clientes]
        )
        dd_barbero = ft.Dropdown(
            label="Barbero",
            options=[ft.dropdown.Option(key=str(b.id), text=b.nombre) for b in barberos]
        )
        dd_servicio = ft.Dropdown(
            label="Servicio",
            options=[ft.dropdown.Option(key=str(s.id), text=s.nombre_servicio) for s in servicios]
        )
        tf_notas = ft.TextField(
            label="Notas (opcional)",
            hint_text="Indicaciones especiales",
            multiline=True,
            min_lines=2,
            max_lines=3
        )

        txt_fecha = ft.Text("Sin fecha seleccionada", color=color_acento, size=13, weight="bold")
        txt_hora = ft.Text("Sin hora seleccionada", color=color_acento, size=13, weight="bold")

        date_picker = ft.DatePicker()
        time_picker = ft.TimePicker()

        def on_fecha_change(e):
            if date_picker.value:
                self._fecha_seleccionada = date_picker.value.date()
                txt_fecha.value = self._fecha_seleccionada.strftime("%d/%m/%Y")
                self.m.page.update()

        def on_hora_change(e):
            if time_picker.value:
                self._hora_seleccionada = time_picker.value
                txt_hora.value = self._hora_seleccionada.strftime("%I:%M %p")
                self.m.page.update()

        date_picker.on_change = on_fecha_change
        time_picker.on_change = on_hora_change

        self.m.page.overlay[:] = [
            c for c in self.m.page.overlay
            if not isinstance(c, (ft.DatePicker, ft.TimePicker))
        ]
        self.m.page.overlay.extend([date_picker, time_picker])

        seccion_fecha_hora = ft.Container(
            bgcolor=background_card,
            border_radius=12,
            border=ft.border.all(1, color_borde),
            padding=12,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Text("Fecha y Hora de la Cita", color=color_texto, size=13, weight="bold"),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Icon(ft.Icons.CALENDAR_TODAY, color=color_acento, size=18),
                                    txt_fecha,
                                ]
                            ),
                            boton("Seleccionar Fecha", icon=ft.Icons.EDIT_CALENDAR, w=160,
                                  onclick=lambda e: self.m.page.open(date_picker)),
                        ]
                    ),
                    ft.Divider(height=1, color=color_borde),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Icon(ft.Icons.ACCESS_TIME, color=color_acento, size=18),
                                    txt_hora,
                                ]
                            ),
                            boton("Seleccionar Hora", icon=ft.Icons.SCHEDULE, w=160,
                                  onclick=lambda e: self.m.page.open(time_picker)),
                        ]
                    ),
                ]
            )
        )

        def guardar(e):
            try:
                if not dd_cliente.value:
                    raise ValueError("Debes seleccionar un cliente.")
                if not dd_barbero.value:
                    raise ValueError("Debes seleccionar un barbero.")
                if not dd_servicio.value:
                    raise ValueError("Debes seleccionar un servicio.")
                if not self._fecha_seleccionada:
                    raise ValueError("Debes seleccionar una fecha.")
                if not self._hora_seleccionada:
                    raise ValueError("Debes seleccionar una hora.")

                fecha_hora_dt = datetime.combine(
                    self._fecha_seleccionada,
                    self._hora_seleccionada
                )

                self._svc_cita.create(
                    cliente_id=int(dd_cliente.value),
                    barbero_id=int(dd_barbero.value),
                    servicio_id=int(dd_servicio.value),
                    fecha_hora=fecha_hora_dt,
                    notas=tf_notas.value.strip() if tf_notas.value else None
                )

                dlg_callback(
                    self.m, e, self.m.page,
                    "Cita Agendada",
                    texto("La cita fue agendada exitosamente.", color=color_exito),
                    win_height=120,
                    icon=ft.Icons.CHECK_CIRCLE
                )
                self.mostrar()

            except Exception as ex:
                dlg_callback(
                    self.m, e, self.m.page,
                    "Error",
                    texto(f"{ex}", color=color_error),
                    win_height=120,
                    icon=ft.Icons.ERROR
                )

        form_col = ft.Column(
            controls=[
                dd_cliente,
                dd_barbero,
                dd_servicio,
                seccion_fecha_hora,
                tf_notas
            ],
            spacing=10
        )

        cont = ContainerAccion(
            h=80,
            botones=[
                boton("← Volver", icon=ft.Icons.ARROW_BACK, w=130,
                      onclick=lambda e: self.m.volver_atras()),
                boton("Nueva Cita", icon=ft.Icons.CALENDAR_MONTH, w=160,
                      onclick=lambda e: dlg_callback(
                          self.m, e, self.m.page,
                          "Agendar Cita",
                          form_col,
                          win_height=560,
                          icon=ft.Icons.CALENDAR_MONTH,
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
        if self._tabla:
            try:
                self._tabla.update()
            except Exception:
                pass