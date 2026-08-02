import flet as ft
from App.views.resizes import VistaBase
from config.barra_acciones import ContainerAccion
from config.botones_app import boton
from config.tipografia import texto
from config.variables import color_exito, color_error, color_acento, background_card, color_borde, color_texto
from utils.dialogo import dlg_callback
from utils.tablas import DataTableManager

class RegistrarPagoView(VistaBase):
    def __init__(self, mediador):
        super().__init__(mediador)
        self._tabla = None
        self._svc_pago = mediador._pago_service
        self._svc_cita = mediador._cita_service

    def _listar(self, offset=0, limit=20):
        items = [
            (p.id, p.cita_id, p.monto, p.metodo,
             p.fecha_pago.strftime("%d/%m/%Y %H:%M"))
            for p in self._svc_pago.get_all(offset, limit)
        ]
        total = self._svc_pago.count()
        return items, total

    def mostrar(self):
        self.m.main.controls.clear()
        self.m._limpiar_containers()
        self.m._restaurar_pickers()

        if self._tabla is None:
            self._tabla = DataTableManager(
                main=self.m.main,
                dlg=self.m.show_dlg,
                page=self.m.page,
                listar=self._listar
            )
            self._tabla.render_with_pagination(
                head_table="pagos",
                table_items=["id", "cita_id", "monto", "metodo", "fecha_pago"],
                page_size=20,
                services={"pagos": self._svc_pago}
            )
        else:
            self._tabla._load_page("pagos", page=1, page_size=20)

        # ✅ obtener citas para el dropdown — solo confirmadas o pendientes
        from datetime import date, timedelta
        from config.variables import background_secundario, color_subtitulo

        hoy = date.today()
        rango_actual = ["hoy"]

        try:
            todas_citas = self._svc_cita.get_all(offset=0, limit=500)
            citas_activas = [r for r in todas_citas if r[5].strip().lower() in ("confirmada", "pendiente")]
        except Exception:
            citas_activas = []

        citas_dict = {c[0]: c for c in citas_activas}

        txt_cliente_destacado = ft.Text("Selecciona una cita", color=color_subtitulo, size=13)
        txt_detalle_destacado = ft.Text("", color=color_texto, size=11)
        card_cliente = ft.Container(
            bgcolor="#1E1E1E",
            border=ft.border.all(1, color_borde),
            border_radius=10,
            padding=10,
            content=ft.Column(
                spacing=3,
                controls=[
                    ft.Row(
                        spacing=6,
                        controls=[
                            ft.Icon(ft.Icons.PERSON, color=color_acento, size=16),
                            txt_cliente_destacado,
                        ]
                    ),
                    txt_detalle_destacado
                ]
            )
        )

        dd_cita = ft.Dropdown(
            label="Cita a pagar",
            hint_text="Selecciona la cita a pagar",
            options=[]
        )
        tf_monto = ft.TextField(label="Monto (COP)", hint_text="Ej: 50000", keyboard_type=ft.KeyboardType.NUMBER)
        dd_metodo = ft.Dropdown(
            label="Método de pago",
            value="efectivo",
            options=[
                ft.dropdown.Option("efectivo", "Efectivo"),
                ft.dropdown.Option("transferencia", "Transferencia"),
                ft.dropdown.Option("tarjeta", "Tarjeta"),
            ]
        )

        tf_buscar = ft.TextField(
            hint_text="Buscar cliente o barbero...",
            height=38,
            content_padding=ft.padding.symmetric(horizontal=10, vertical=4),
            text_size=12
        )

        def al_seleccionar_cita(e):
            if dd_cita.value:
                cid = int(dd_cita.value)
                cita = citas_dict.get(cid)
                if cita:
                    txt_cliente_destacado.value = f"Cliente: {cita[7]}"
                    txt_cliente_destacado.color = color_acento
                    txt_cliente_destacado.weight = "bold"

                    txt_detalle_destacado.value = (
                        f"✂️ Servicio: {cita[9]}  |  💈 Barbero: {cita[8]}\n"
                        f"🕒 Hora: {cita[4].strftime('%d/%m %I:%M %p')}"
                    )

                    card_cliente.bgcolor = "#2A2200"
                    card_cliente.border = ft.border.all(1, color_acento)

                    try:
                        srv = self.m._servicio_service.get_by_id(cita[3])
                        if srv and srv.precio:
                            tf_monto.value = str(srv.precio)
                    except Exception:
                        pass

                    try:
                        if card_cliente.page:
                            card_cliente.update()
                        if tf_monto.page:
                            tf_monto.update()
                    except Exception:
                        pass

        dd_cita.on_change = al_seleccionar_cita

        def filtrar_citas():
            rango = rango_actual[0]
            texto_busqueda = tf_buscar.value.strip().lower() if tf_buscar.value else ""

            filtradas = []
            for c in citas_activas:
                fecha_c = c[4].date()
                if rango == "hoy" and fecha_c != hoy:
                    continue
                elif rango == "semana" and not (hoy - timedelta(days=7) <= fecha_c <= hoy + timedelta(days=7)):
                    continue

                if texto_busqueda:
                    match_cliente = texto_busqueda in c[7].lower()
                    match_barbero = texto_busqueda in c[8].lower()
                    match_servicio = texto_busqueda in c[9].lower()
                    if not (match_cliente or match_barbero or match_servicio):
                        continue

                filtradas.append(c)

            filtradas.sort(key=lambda x: x[4])

            dd_cita.options = [
                ft.dropdown.Option(
                    key=str(c[0]),
                    text=f"👤 {c[7]} — {c[9]} ({c[4].strftime('%I:%M %p')})"
                )
                for c in filtradas
            ]
            if filtradas:
                dd_cita.value = str(filtradas[0][0])
                al_seleccionar_cita(None)
            else:
                dd_cita.value = None
                txt_cliente_destacado.value = "No se encontraron citas"
                txt_cliente_destacado.color = color_subtitulo
                txt_detalle_destacado.value = ""
                card_cliente.bgcolor = "#1E1E1E"
                card_cliente.border = ft.border.all(1, color_borde)
                if card_cliente.page:
                    try:
                        card_cliente.update()
                    except Exception:
                        pass

            if dd_cita.page:
                try:
                    dd_cita.update()
                except Exception:
                    pass

        tf_buscar.on_change = lambda e: filtrar_citas()

        def btn_rango(label, key):
            def onclick(e):
                rango_actual[0] = key
                row_pills.controls = [btn_rango("Hoy", "hoy"), btn_rango("Esta semana", "semana"), btn_rango("Todas", "todas")]
                filtrar_citas()
                if row_pills.page:
                    try:
                        row_pills.update()
                    except Exception:
                        pass

            activo = (rango_actual[0] == key)
            return ft.Container(
                padding=ft.padding.symmetric(horizontal=12, vertical=6),
                border_radius=8,
                bgcolor=color_acento if activo else background_secundario,
                on_click=onclick,
                content=ft.Text(
                    label, size=11,
                    weight="bold" if activo else "normal",
                    color="#111111" if activo else color_subtitulo
                )
            )

        row_pills = ft.Row(
            spacing=6,
            controls=[
                btn_rango("Hoy", "hoy"),
                btn_rango("Esta semana", "semana"),
                btn_rango("Todas", "todas")
            ]
        )

        filtrar_citas()

        def guardar(e):
            if not dd_cita.value or not tf_monto.value:
                dlg_callback(
                    self.m, e, self.m.page,
                    "Campos incompletos",
                    texto("Cita y monto son obligatorios", color=color_error),
                    win_height=100,
                    icon=ft.Icons.WARNING
                )
                return
            try:
                cita_id = int(dd_cita.value)
                self._svc_pago.create(
                    cita_id=cita_id,
                    monto=int(tf_monto.value.strip()),
                    metodo=dd_metodo.value or "efectivo"
                )
                self._svc_cita.cambiar_estado(cita_id, "Finalizada")
                dd_cita.value = None
                tf_monto.value = ""
                self._tabla._load_page("pagos", page=1, page_size=20)
                dlg_callback(
                    self.m, e, self.m.page,
                    "Pago registrado",
                    texto("Pago registrado exitosamente. La cita cambió a estado 'Finalizada'", color=color_exito),
                    win_height=120,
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

        form_col = ft.Column(
            controls=[row_pills, tf_buscar, dd_cita, card_cliente, tf_monto, dd_metodo],
            spacing=10
        )

        cont = ContainerAccion(
            h=80,
            botones=[
                boton("← Volver", icon=ft.Icons.ARROW_BACK, w=130,
                      onclick=lambda e: self.m.volver_atras()),
                boton("Registrar Pago", icon=ft.Icons.PAID, w=170,
                      onclick=lambda e: dlg_callback(
                          self.m, e, self.m.page,
                          "Registrar Pago",
                          form_col,
                          win_height=420,
                          icon=ft.Icons.PAID,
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