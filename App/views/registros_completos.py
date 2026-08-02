import flet as ft
from datetime import date, datetime, timedelta
from App.views.resizes import VistaBase
from config.barra_acciones import ContainerAccion
from config.botones_app import boton
from config.tipografia import texto
from config.variables import (
    background_card, color_borde, color_acento, color_texto,
    color_subtitulo, color_exito, color_error, color_info,
    background_secundario
)
from utils.dialogo import dlg_callback
from utils.tablas import DataTableManager
from UI.widgets.usuario_widget import usuario_widget, notificaciones_widget

class RegistrosView(VistaBase):
    def __init__(self, mediador):
        super().__init__(mediador)
        self._tab_actual = "clientes"
        self._tabla_clientes = None
        self._tabla_barberos = None
        self._container_principal = None
        self._panel_resumen = None

    def on_resize(self):
        if self._container_principal and self._container_principal.page:
            try:
                ancho = self._get_ancho()
                self._container_principal.width = ancho
                self._container_principal.update()
            except Exception:
                pass

    # ==========================================
    # PANEL DE RESUMEN (columna derecha)
    # ==========================================
    def _item_resumen(self, icon, titulo, valor, subtitulo, on_click=None):
        return ft.Container(
            bgcolor=background_secundario,
            border_radius=12,
            padding=14,
            on_click=on_click,
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Row(
                        spacing=12,
                        controls=[
                            ft.Container(
                                width=40, height=40,
                                border_radius=10,
                                bgcolor="#1A1A00",
                                alignment=ft.alignment.center,
                                content=ft.Icon(icon, color=color_acento, size=18),
                            ),
                            ft.Column(
                                spacing=0,
                                controls=[
                                    ft.Text(titulo, color=color_subtitulo, size=12),
                                    ft.Text(str(valor), color=color_texto, size=20, weight="bold"),
                                    ft.Text(subtitulo, color=color_exito, size=11),
                                ]
                            )
                        ]
                    ),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT, color=color_subtitulo, size=18),
                ]
            )
        )

    def _build_panel_resumen(self):
        m = self.m
        total_clientes = m._cliente_service.count()
        total_barberos = m._barbero_service.count()
        total_citas = m._cita_service.count()
        total_pagos = m._pago_service.count()

        return ft.Container(
            width=280,
            bgcolor=background_card,
            border_radius=16,
            border=ft.border.all(1, color_borde),
            padding=16,
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Text("Resumen de registros", color=color_texto, size=15, weight="bold"),
                    self._item_resumen(
                        ft.Icons.GROUP, "Clientes", total_clientes, "Total registrados",
                        on_click=lambda e: self._cambiar_tab("clientes")
                    ),
                    self._item_resumen(
                        ft.Icons.CONTENT_CUT, "Barberos", total_barberos, "Total registrados",
                        on_click=lambda e: self._cambiar_tab("barberos")
                    ),
                    self._item_resumen(
                        ft.Icons.CALENDAR_MONTH, "Citas", total_citas, "Esta semana",
                        on_click=lambda e: self._cambiar_tab("citas")
                    ),
                    self._item_resumen(
                        ft.Icons.PAID, "Pagos", total_pagos, "Este mes",
                        on_click=lambda e: self._cambiar_tab("pagos")
                    ),
                ]
            )
        )

    # ==========================================
    # ACCIONES RÁPIDAS
    # ==========================================
    def _accion_rapida_card(self, titulo, subtitulo, icon, onclick):
        return ft.Container(
            expand=True,
            height=100,
            bgcolor=background_card,
            border_radius=14,
            border=ft.border.all(1, color_borde),
            on_click=onclick,
            padding=14,
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=4,
                controls=[
                    ft.Icon(icon, color=color_acento, size=24),
                    ft.Text(titulo, color=color_texto, size=13, weight="bold", text_align=ft.TextAlign.CENTER),
                    ft.Text(subtitulo, color=color_subtitulo, size=10, text_align=ft.TextAlign.CENTER),
                ]
            )
        )

    def _build_acciones_rapidas(self):
        m = self.m
        return ft.ResponsiveRow(
            spacing=10,
            controls=[
                ft.Container(
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 2},
                    content=self._accion_rapida_card("Registrar cliente", "Nuevo cliente", ft.Icons.GROUP_ADD, lambda e: self._dialogo_cliente())
                ),
                ft.Container(
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 2},
                    content=self._accion_rapida_card("Registrar barbero", "Nuevo barbero", ft.Icons.CONTENT_CUT, lambda e: self._dialogo_barbero())
                ),
                ft.Container(
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 2},
                    content=self._accion_rapida_card("Nueva cita", "Agendar cita", ft.Icons.CALENDAR_MONTH, lambda e: m.manejar_accion("servicios"))
                ),
                ft.Container(
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 2},
                    content=self._accion_rapida_card("Registrar pago", "Registrar pago", ft.Icons.PAID, lambda e: self._dialogo_pago())
                ),
                ft.Container(
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 2},
                    content=self._accion_rapida_card("Respaldar datos", "Exportar JSON", ft.Icons.BACKUP, lambda e: self._respaldar_datos())
                ),
                ft.Container(
                    col={"xs": 12, "sm": 6, "md": 4, "lg": 2},
                    content=self._accion_rapida_card("Restaurar datos", "Importar JSON", ft.Icons.RESTORE_PAGE, lambda e: self._restaurar_datos())
                ),
            ]
        )

    # ==========================================
    # PESTAÑAS
    # ==========================================
    def _tab_boton(self, label, icon, key):
        activo = self._tab_actual == key
        return ft.Container(
            padding=ft.padding.symmetric(horizontal=16, vertical=10),
            border=ft.border.only(
                bottom=ft.border.BorderSide(2, color_acento if activo else "transparent")
            ),
            on_click=lambda e: self._cambiar_tab(key),
            content=ft.Row(
                spacing=6,
                controls=[
                    ft.Icon(icon, size=16, color=color_acento if activo else color_subtitulo),
                    ft.Text(
                        label, size=13,
                        color=color_acento if activo else color_subtitulo,
                        weight="bold" if activo else "normal"
                    )
                ]
            )
        )

    def _build_tabs(self):
        return ft.Container(
            border=ft.border.only(bottom=ft.border.BorderSide(1, color_borde)),
            content=ft.Row(
                spacing=4,
                alignment=ft.MainAxisAlignment.START,
                controls=[
                    self._tab_boton("Clientes", ft.Icons.GROUP, "clientes"),
                    self._tab_boton("Barberos", ft.Icons.CONTENT_CUT, "barberos"),
                    self._tab_boton("Servicios", ft.Icons.LIST_ALT, "servicios"),
                    self._tab_boton("Citas", ft.Icons.CALENDAR_MONTH, "citas"),
                    self._tab_boton("Pagos", ft.Icons.PAID, "pagos"),
                ]
            )
        )

    def _cambiar_tab(self, key):
        self._tab_actual = key
        self.mostrar()

    # ==========================================
    # TABLA CLIENTES
    # ==========================================
    def _listar_clientes(self, offset=0, limit=20):
        items = [
            (c.id, c.nombre, c.telefono, c.email or "-", c.fecha_creacion.strftime("%d/%m/%Y"))
            for c in self.m._cliente_service.get_all(offset, limit)
        ]
        total = self.m._cliente_service.count()
        return items, total

    def _tab_clientes(self):
        if self._tabla_clientes is None:
            self._tabla_clientes = DataTableManager(
                main=self.m.main, dlg=self.m.show_dlg, page=self.m.page,
                listar=self._listar_clientes
            )
            self._tabla_clientes.render_with_pagination(
                head_table="clientes",
                table_items=["id", "nombre", "telefono", "email", "fecha_registro"],
                page_size=10,
                services={"clientes": self.m._cliente_service}
            )
        else:
            self._tabla_clientes._load_page("clientes", page=self._tabla_clientes.current_page, page_size=self._tabla_clientes.page_size)
        return ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=12,
            controls=[
                self._encabezado_tabla(
                    "Clientes registrados", ft.Icons.GROUP,
                    "+ Nuevo cliente", lambda e: self._dialogo_cliente()
                ),
                self._tabla_clientes
            ]
        )

    # ==========================================
    # TABLA BARBEROS
    # ==========================================
    def _listar_barberos(self, offset=0, limit=20):
        items = [
            (b.id, b.nombre, b.telefono, "Activo" if b.activo else "Inactivo", b.fecha_creacion.strftime("%d/%m/%Y"))
            for b in self.m._barbero_service.get_all(offset, limit)
        ]
        total = self.m._barbero_service.count()
        return items, total

    def _tab_barberos(self):
        if self._tabla_barberos is None:
            self._tabla_barberos = DataTableManager(
                main=self.m.main, dlg=self.m.show_dlg, page=self.m.page,
                listar=self._listar_barberos
            )
            self._tabla_barberos.render_with_pagination(
                head_table="barberos",
                table_items=["id", "nombre", "telefono", "estado", "fecha_registro"],
                page_size=10,
                services={"barberos": self.m._barbero_service}
            )
        else:
            self._tabla_barberos._load_page("barberos", page=self._tabla_barberos.current_page, page_size=self._tabla_barberos.page_size)
        return ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=12,
            controls=[
                self._encabezado_tabla(
                    "Barberos registrados", ft.Icons.CONTENT_CUT,
                    "+ Nuevo barbero", lambda e: self._dialogo_barbero()
                ),
                self._tabla_barberos
            ]
        )

    # ==========================================
    # TABLA SERVICIOS (NUEVA PESTAÑA EN REGISTROS)
    # ==========================================
    def _listar_servicios(self, offset=0, limit=20):
        items = [
            (
                s.id,
                s.nombre_servicio,
                f"$ {s.precio:,}".replace(",", "."),
                f"{s.tiempo_estimado} min",
                "Disponible" if s.disponible else "No disponible"
            )
            for s in self.m._servicio_service.get_all(offset, limit)
        ]
        total = self.m._servicio_service.count()
        return items, total

    def _tab_servicios(self):
        if not hasattr(self, "_tabla_servicios") or self._tabla_servicios is None:
            self._tabla_servicios = DataTableManager(
                main=self.m.main, dlg=self.m.show_dlg, page=self.m.page,
                listar=self._listar_servicios
            )
            self._tabla_servicios.render_with_pagination(
                head_table="servicios",
                table_items=["id", "nombre", "precio", "tiempo", "estado"],
                page_size=10,
                services={"servicios": self.m._servicio_service}
            )
        else:
            self._tabla_servicios._load_page("servicios", page=self._tabla_servicios.current_page, page_size=self._tabla_servicios.page_size)
        return ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=12,
            controls=[
                self._encabezado_tabla(
                    "Servicios registrados", ft.Icons.LIST_ALT,
                    "+ Nuevo servicio", lambda e: self._dialogo_servicio()
                ),
                self._tabla_servicios
            ]
        )

    # ==========================================
    # TABLA CITAS
    # ==========================================
    def _fila_cita_estado(self, cita_id, cliente, barbero, servicio, fecha_hora, estado):
        colores = {
            "Confirmada": color_exito,
            "Pendiente": color_info,
            "Cancelada": color_error,
            "Finalizada": color_subtitulo,
        }
        color_estado = colores.get(estado, color_info)

        def cambiar(nuevo_estado):
            try:
                self.m._cita_service.cambiar_estado(cita_id, nuevo_estado)
                self.mostrar()
            except Exception as ex:
                print(f"Error cambiando estado: {ex}")

        menu_estado = ft.PopupMenuButton(
            content=ft.Container(
                bgcolor=ft.Colors.with_opacity(0.15, color_estado),
                padding=ft.padding.symmetric(horizontal=10, vertical=5),
                border_radius=8,
                content=ft.Row(
                    spacing=4,
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Text(estado, color=color_estado, size=11, weight="bold"),
                        ft.Icon(ft.Icons.ARROW_DROP_DOWN, color=color_estado, size=14),
                    ]
                )
            ),
            items=[
                ft.PopupMenuItem(text="Confirmada", on_click=lambda e: cambiar("Confirmada")),
                ft.PopupMenuItem(text="Pendiente", on_click=lambda e: cambiar("Pendiente")),
                ft.PopupMenuItem(text="Finalizada", on_click=lambda e: cambiar("Finalizada")),
                ft.PopupMenuItem(text="Cancelada", on_click=lambda e: cambiar("Cancelada")),
            ]
        )

        from utils.dialogo_editar_cita import abrir_dialogo_editar_cita

        btn_editar = ft.IconButton(
            icon=ft.Icons.EDIT_OUTLINED,
            icon_color=color_acento,
            icon_size=18,
            tooltip="Editar Cita",
            on_click=lambda e, cid=cita_id: abrir_dialogo_editar_cita(
                self.m, e, self.m.page, cid, reload_callback=lambda: self.mostrar()
            )
        )

        return ft.Container(
            expand=True,
            padding=ft.padding.symmetric(horizontal=16, vertical=10),
            border=ft.border.only(bottom=ft.border.BorderSide(0.5, color_borde)),
            content=ft.Row(
                expand=True,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text(fecha_hora, color=color_acento, size=12, weight="bold", expand=1),
                    ft.Text(cliente, color=color_texto, size=12, expand=2),
                    ft.Text(barbero, color=color_texto, size=12, expand=2),
                    ft.Text(servicio, color=color_subtitulo, size=12, expand=2),
                    ft.Row(
                        spacing=4,
                        controls=[
                            menu_estado,
                            btn_editar,
                        ]
                    ),
                ]
            )
        )

    def _tab_citas(self):
        if not hasattr(self, "_citas_pag_actual"):
            self._citas_pag_actual = 1
        if not hasattr(self, "_citas_page_size"):
            self._citas_page_size = 10

        total_registros = self.m._cita_service.count()
        num_paginas = max(1, (total_registros + self._citas_page_size - 1) // self._citas_page_size)

        if self._citas_pag_actual > num_paginas:
            self._citas_pag_actual = num_paginas

        offset = (self._citas_pag_actual - 1) * self._citas_page_size

        try:
            citas = self.m._cita_service.get_all(offset=offset, limit=self._citas_page_size)
        except Exception:
            citas = []

        filas = [
            self._fila_cita_estado(
                row[0], row[7], row[8], row[9],
                row[4].strftime("%d/%m %I:%M %p"), row[5]
            )
            for row in citas
        ]

        def cambiar_pag_citas(nueva_pag):
            self._citas_pag_actual = min(max(1, nueva_pag), num_paginas)
            self.mostrar()

        disabled_prev = (self._citas_pag_actual <= 1)
        disabled_next = (self._citas_pag_actual >= num_paginas)

        btn_prev = ft.ElevatedButton(
            "← Anterior",
            disabled=disabled_prev,
            style=ft.ButtonStyle(
                bgcolor=color_acento if not disabled_prev else "#2A2A2A",
                color="#111111" if not disabled_prev else "#666666",
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            on_click=lambda e: cambiar_pag_citas(self._citas_pag_actual - 1)
        )
        btn_next = ft.ElevatedButton(
            "Siguiente →",
            disabled=disabled_next,
            style=ft.ButtonStyle(
                bgcolor=color_acento if not disabled_next else "#2A2A2A",
                color="#111111" if not disabled_next else "#666666",
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            on_click=lambda e: cambiar_pag_citas(self._citas_pag_actual + 1)
        )

        txt_pag = ft.Text(
            f"Página {self._citas_pag_actual} de {num_paginas}",
            color=color_acento,
            size=12,
            weight="bold"
        )

        row_paginacion = ft.Container(
            padding=ft.padding.symmetric(vertical=12),
            alignment=ft.alignment.center,
            content=ft.Row(
                controls=[btn_prev, txt_pag, btn_next],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=16
            )
        )

        return ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=12,
            controls=[
                self._encabezado_tabla(
                    "Citas registradas", ft.Icons.CALENDAR_MONTH,
                    "+ Nueva cita", lambda e: self.m.manejar_accion("servicios")
                ),
                ft.Container(
                    expand=True,
                    bgcolor=background_card,
                    border_radius=16,
                    border=ft.border.all(1, color_borde),
                    padding=16,
                    alignment=ft.alignment.center,
                    content=ft.Column(
                        expand=True,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                        spacing=0,
                        controls=(filas + [row_paginacion]) if filas else [
                            ft.Container(
                                alignment=ft.alignment.center,
                                padding=20,
                                content=ft.Text("No hay citas registradas", color=color_subtitulo, size=14)
                            )
                        ]
                    )
                )
            ]
        )

    # ==========================================
    # TABLA PAGOS
    # ==========================================
    def _tab_pagos(self):
        svc = self.m._pago_service
        svc_cita = self.m._cita_service
        hoy = date.today()
        total_hoy = svc.total_por_dia(hoy)
        total_mes = svc.total_por_mes(hoy.year, hoy.month)

        if not hasattr(self, "_pagos_pag_actual"):
            self._pagos_pag_actual = 1
        if not hasattr(self, "_pagos_page_size"):
            self._pagos_page_size = 10

        total_registros = svc.count()
        num_paginas = max(1, (total_registros + self._pagos_page_size - 1) // self._pagos_page_size)
        
        # Ajustar si la página actual supera el nuevo total
        if self._pagos_pag_actual > num_paginas:
            self._pagos_pag_actual = num_paginas

        offset = (self._pagos_pag_actual - 1) * self._pagos_page_size

        try:
            pagos = svc.get_all(offset=offset, limit=self._pagos_page_size)
            citas = {r[0]: r for r in svc_cita.get_all(offset=0, limit=500)}
        except Exception:
            pagos = []
            citas = {}

        filas = []
        for p in pagos:
            cita_info = citas.get(p.cita_id)
            cliente_nombre = cita_info[7] if cita_info else f"Cita #{p.cita_id}"
            filas.append(
                ft.Container(
                    expand=True,
                    padding=ft.padding.symmetric(horizontal=16, vertical=10),
                    border=ft.border.only(bottom=ft.border.BorderSide(0.5, color_borde)),
                    content=ft.Row(
                        expand=True,
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(f"#{p.id}", color=color_acento, size=12, weight="bold", expand=1),
                            ft.Text(cliente_nombre, color=color_texto, size=12, expand=2),
                            ft.Text(f"$ {p.monto:,}".replace(",", "."), color=color_exito, size=13, weight="bold", expand=2),
                            ft.Text(p.metodo.capitalize(), color=color_subtitulo, size=12, expand=2),
                            ft.Text(p.fecha_pago.strftime("%d/%m/%Y %H:%M"), color=color_subtitulo, size=12, expand=2),
                        ]
                    )
                )
            )

        def cambiar_pag_pagos(nueva_pag):
            self._pagos_pag_actual = min(max(1, nueva_pag), num_paginas)
            self.mostrar()

        disabled_prev = (self._pagos_pag_actual <= 1)
        disabled_next = (self._pagos_pag_actual >= num_paginas)

        btn_prev = ft.ElevatedButton(
            "← Anterior",
            disabled=disabled_prev,
            style=ft.ButtonStyle(
                bgcolor=color_acento if not disabled_prev else "#2A2A2A",
                color="#111111" if not disabled_prev else "#666666",
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            on_click=lambda e: cambiar_pag_pagos(self._pagos_pag_actual - 1)
        )
        btn_next = ft.ElevatedButton(
            "Siguiente →",
            disabled=disabled_next,
            style=ft.ButtonStyle(
                bgcolor=color_acento if not disabled_next else "#2A2A2A",
                color="#111111" if not disabled_next else "#666666",
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            on_click=lambda e: cambiar_pag_pagos(self._pagos_pag_actual + 1)
        )

        txt_pag = ft.Text(
            f"Página {self._pagos_pag_actual} de {num_paginas}",
            color=color_acento,
            size=12,
            weight="bold"
        )

        row_paginacion = ft.Container(
            padding=ft.padding.symmetric(vertical=12),
            alignment=ft.alignment.center,
            content=ft.Row(
                controls=[btn_prev, txt_pag, btn_next],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=16
            )
        )

        return ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=12,
            controls=[
                self._encabezado_tabla(
                    "Pagos registrados", ft.Icons.PAID,
                    "+ Nuevo pago", lambda e: self._dialogo_pago()
                ),
                ft.Row(
                    spacing=12,
                    controls=[
                        ft.Container(
                            expand=True,
                            bgcolor=background_card,
                            border_radius=12,
                            border=ft.border.all(1, color_borde),
                            padding=14,
                            content=ft.Column(
                                spacing=4,
                                controls=[
                                    ft.Text("Total de hoy", color=color_subtitulo, size=12),
                                    ft.Text(f"$ {total_hoy:,}".replace(",", "."), color=color_acento, size=22, weight="bold"),
                                ]
                            )
                        ),
                        ft.Container(
                            expand=True,
                            bgcolor=background_card,
                            border_radius=12,
                            border=ft.border.all(1, color_borde),
                            padding=14,
                            content=ft.Column(
                                spacing=4,
                                controls=[
                                    ft.Text("Total del mes", color=color_subtitulo, size=12),
                                    ft.Text(f"$ {total_mes:,}".replace(",", "."), color=color_acento, size=22, weight="bold"),
                                ]
                            )
                        ),
                    ]
                ),
                ft.Container(
                    expand=True,
                    bgcolor=background_card,
                    border_radius=16,
                    border=ft.border.all(1, color_borde),
                    padding=16,
                    alignment=ft.alignment.center,
                    content=ft.Column(
                        expand=True,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                        spacing=0,
                        controls=(filas + [row_paginacion]) if filas else [
                            ft.Container(
                                alignment=ft.alignment.center,
                                padding=20,
                                content=ft.Text("No hay pagos registrados", color=color_subtitulo, size=14)
                            )
                        ]
                    )
                )
            ]
        )

    # ==========================================
    # ENCABEZADO GENÉRICO DE TABLA
    # ==========================================
    def _encabezado_tabla(self, titulo, icon, btn_texto, btn_onclick):
        tf_buscar = ft.TextField(
            hint_text="Buscar...",
            width=220,
            height=40,
            border_radius=8,
            bgcolor=background_secundario,
            border_color=color_borde,
            content_padding=ft.padding.symmetric(horizontal=12, vertical=8),
            text_size=12,
        )
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.Icon(icon, color=color_acento, size=18),
                        ft.Text(titulo, color=color_texto, size=16, weight="bold"),
                    ]
                ),
                ft.Row(
                    spacing=10,
                    controls=[
                        tf_buscar,
                        ft.ElevatedButton(
                            btn_texto,
                            icon=ft.Icons.ADD,
                            style=ft.ButtonStyle(
                                bgcolor=color_acento,
                                color="#111111",
                                shape=ft.RoundedRectangleBorder(radius=8),
                            ),
                            on_click=btn_onclick
                        )
                    ]
                )
            ]
        )

    # ==========================================
    # DIÁLOGOS DE REGISTRO RÁPIDO
    # ==========================================
    def _dialogo_cliente(self):
        tf_nombre = ft.TextField(label="Nombre completo")
        tf_telefono = ft.TextField(label="Teléfono")
        tf_email = ft.TextField(label="Email (opcional)")

        def guardar(e):
            try:
                self.m._cliente_service.create(
                    nombre=tf_nombre.value.strip(),
                    telefono=tf_telefono.value.strip(),
                    email=tf_email.value.strip() or None
                )
                if self._tabla_clientes:
                    self._tabla_clientes._load_page("clientes", page=1)
                self.mostrar()
            except Exception as ex:
                print(f"Error: {ex}")

        dlg_callback(
            self.m, None, self.m.page,
            "Registrar Cliente",
            ft.Column(controls=[tf_nombre, tf_telefono, tf_email]),
            win_height=250,
            icon=ft.Icons.GROUP_ADD,
            color_icon=color_acento,
            action_def=guardar
        )

    def _dialogo_barbero(self):
        tf_nombre = ft.TextField(label="Nombre completo")
        tf_telefono = ft.TextField(label="Teléfono")

        def guardar(e):
            try:
                self.m._barbero_service.create(
                    nombre=tf_nombre.value.strip(),
                    telefono=tf_telefono.value.strip()
                )
                if self._tabla_barberos:
                    self._tabla_barberos._load_page("barberos", page=1)
                self.mostrar()
            except Exception as ex:
                print(f"Error: {ex}")

        dlg_callback(
            self.m, None, self.m.page,
            "Registrar Barbero",
            ft.Column(controls=[tf_nombre, tf_telefono]),
            win_height=200,
            icon=ft.Icons.CONTENT_CUT,
            color_icon=color_acento,
            action_def=guardar
        )

    def _dialogo_pago(self):
        hoy = date.today()
        rango_actual = ["hoy"]  # mutable container para estado local

        try:
            todas_citas = self.m._cita_service.get_all(offset=0, limit=500)
            citas_activas = [r for r in todas_citas if r[5].strip().lower() in ("confirmada", "pendiente")]
        except Exception:
            citas_activas = []

        citas_dict = {c[0]: c for c in citas_activas}

        # Contenedor destacado para visualizar al cliente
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
            label="Selecciona la Cita a cobrar",
            hint_text="Elige de la lista...",
            options=[]
        )

        tf_monto = ft.TextField(
            label="Monto (COP)",
            hint_text="Monto a cobrar",
            keyboard_type=ft.KeyboardType.NUMBER
        )

        dd_metodo = ft.Dropdown(
            label="Método de pago",
            value="efectivo",
            options=[
                ft.dropdown.Option("efectivo", "Efectivo"),
                ft.dropdown.Option("tarjeta", "Tarjeta Débito/Crédito"),
                ft.dropdown.Option("transferencia", "Transferencia / Nequi / Daviplata"),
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
                    # cita: (id, client_id, barbero_id, servicio_id, fecha_hora, estado, notas, cliente_nombre, barbero_nombre, servicio_nombre)
                    txt_cliente_destacado.value = f"Cliente: {cita[7]}"
                    txt_cliente_destacado.color = color_acento
                    txt_cliente_destacado.weight = "bold"

                    txt_detalle_destacado.value = (
                        f"✂️ Servicio: {cita[9]}  |  💈 Barbero: {cita[8]}\n"
                        f"🕒 Hora: {cita[4].strftime('%d/%m %I:%M %p')}"
                    )

                    card_cliente.bgcolor = "#2A2200"
                    card_cliente.border = ft.border.all(1, color_acento)

                    # Autocompletar precio del servicio (Task 5)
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

            # Ordenar por hora (más próxima primero) - Task 4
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
                return
            try:
                monto = int(tf_monto.value.strip())
                cita_id = int(dd_cita.value)
                metodo = dd_metodo.value
                self.m._pago_service.create(cita_id=cita_id, monto=monto, metodo=metodo)
                self.m._cita_service.cambiar_estado(cita_id, "Finalizada")
                self.mostrar()
            except Exception as ex:
                print(f"Error registrando pago: {ex}")

        contenido_dlg = ft.Column(
            spacing=10,
            controls=[
                row_pills,
                tf_buscar,
                dd_cita,
                card_cliente,
                tf_monto,
                dd_metodo,
            ]
        )

        dlg_callback(
            self.m, None, self.m.page,
            "Registrar Pago",
            contenido_dlg,
            win_height=420,
            icon=ft.Icons.PAID,
            color_icon=color_acento,
            action_def=guardar
        )

    def _dialogo_servicio(self):
        tf_nombre = ft.TextField(label="Nombre del servicio", hint_text="Ej: Corte y barba")
        tf_precio = ft.TextField(label="Precio (COP)", hint_text="Ej: 30000", keyboard_type=ft.KeyboardType.NUMBER)
        tf_tiempo = ft.TextField(label="Tiempo estimado (minutos)", hint_text="Ej: 30", keyboard_type=ft.KeyboardType.NUMBER)
        sw_disponible = ft.Switch(label="Disponible", value=True)

        def guardar(e):
            if not tf_nombre.value or not tf_precio.value:
                return
            try:
                self.m._servicio_service.create(
                    nombre_servicio=tf_nombre.value.strip(),
                    precio=int(tf_precio.value.strip()),
                    tiempo_estimado=int(tf_tiempo.value.strip()) if tf_tiempo.value else 30,
                    disponible=sw_disponible.value
                )
                if hasattr(self, "_tabla_servicios") and self._tabla_servicios:
                    self._tabla_servicios._load_page("servicios", page=1)
                self.mostrar()
            except Exception as ex:
                print(f"Error registrando servicio: {ex}")

        dlg_callback(
            self.m, None, self.m.page,
            "Registrar Servicio",
            ft.Column(controls=[tf_nombre, tf_precio, tf_tiempo, sw_disponible], spacing=10),
            win_height=320,
            icon=ft.Icons.CONTENT_CUT,
            color_icon=color_acento,
            action_def=guardar
        )

    # ==========================================
    # RESPALDO Y RESTAURACIÓN (JSON)
    # ==========================================
    def _respaldar_datos(self):
        if hasattr(self, "_file_picker_save") and self._file_picker_save:
            from datetime import datetime
            nom_def = f"backup_barberia_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
            self._file_picker_save.save_file(
                file_name=nom_def,
                allowed_extensions=["json"],
                dialog_title="Guardar respaldo de datos"
            )

    def _on_backup_save_result(self, e: ft.FilePickerResultEvent):
        if e.path:
            try:
                res = self.m._backup_service.exportar_backup(e.path)
                dlg_callback(
                    self.m, None, self.m.page,
                    "Respaldo completado",
                    ft.Column(
                        controls=[
                            ft.Text("El respaldo fue generado exitosamente.", color=color_exito, weight="bold"),
                            ft.Text(f"• Clientes: {res['clientes']}"),
                            ft.Text(f"• Barberos: {res['barberos']}"),
                            ft.Text(f"• Servicios: {res['servicios']}"),
                            ft.Text(f"• Citas: {res['citas']}"),
                            ft.Text(f"• Pagos: {res['pagos']}"),
                        ],
                        spacing=4
                    ),
                    win_height=200,
                    icon=ft.Icons.BACKUP,
                    color_icon=color_exito
                )
            except Exception as ex:
                dlg_callback(
                    self.m, None, self.m.page,
                    "Error al respaldar",
                    ft.Text(str(ex), color=color_error),
                    win_height=120,
                    icon=ft.Icons.ERROR
                )

    def _restaurar_datos(self):
        if hasattr(self, "_file_picker_pick") and self._file_picker_pick:
            self._file_picker_pick.pick_files(
                allowed_extensions=["json"],
                dialog_title="Seleccionar archivo de respaldo (.json)"
            )

    def _on_backup_pick_result(self, e: ft.FilePickerResultEvent):
        if e.files and len(e.files) > 0:
            ruta_archivo = e.files[0].path

            def ejecutar_restauracion(e_confirm):
                try:
                    res = self.m._backup_service.importar_backup(ruta_archivo)
                    self.mostrar()
                    dlg_callback(
                        self.m, e_confirm, self.m.page,
                        "Restauración exitosa",
                        ft.Column(
                            controls=[
                                ft.Text("Se han restaurado todos los datos exitosamente:", color=color_exito, weight="bold"),
                                ft.Text(f"• Clientes: {res['clientes']}"),
                                ft.Text(f"• Barberos: {res['barberos']}"),
                                ft.Text(f"• Servicios: {res['servicios']}"),
                                ft.Text(f"• Citas: {res['citas']}"),
                                ft.Text(f"• Pagos: {res['pagos']}"),
                            ],
                            spacing=4
                        ),
                        win_height=220,
                        icon=ft.Icons.RESTORE,
                        color_icon=color_exito
                    )
                except Exception as ex:
                    dlg_callback(
                        self.m, e_confirm, self.m.page,
                        "Error al restaurar",
                        ft.Text(f"El respaldo no es válido o está corrupto.\n\nDetalle: {ex}", color=color_error),
                        win_height=160,
                        icon=ft.Icons.ERROR
                    )

            dlg_callback(
                self.m, None, self.m.page,
                "⚠️ ¿CONFIRMAR RESTAURACIÓN?",
                ft.Column(
                    controls=[
                        ft.Text(
                            "ADVERTENCIA: Esta acción BORRARÁ TODOS los datos actuales de la aplicación "
                            "y los reemplazará con la información del archivo de respaldo.",
                            color=color_error,
                            weight="bold",
                            size=13
                        ),
                        ft.Text(f"Archivo: {ruta_archivo}", color=color_subtitulo, size=11),
                        ft.Text("¿Deseas continuar?", color=color_texto, size=12)
                    ],
                    spacing=10
                ),
                win_height=240,
                icon=ft.Icons.WARNING_AMBER,
                color_icon=color_error,
                action_def=ejecutar_restauracion,
                icon_btn=ft.Icons.RESTORE
            )

    # ==========================================
    # MOSTRAR
    # ==========================================
    def mostrar(self):
        self.m.main.controls.clear()
        self.m._limpiar_containers()
        self.m._restaurar_pickers()

        if not hasattr(self, "_file_picker_save") or self._file_picker_save is None:
            self._file_picker_save = ft.FilePicker(on_result=self._on_backup_save_result)
            self._file_picker_pick = ft.FilePicker(on_result=self._on_backup_pick_result)

        self.m.page.overlay[:] = [
            c for c in self.m.page.overlay
            if not isinstance(c, ft.FilePicker)
        ]
        self.m.page.overlay.extend([self._file_picker_save, self._file_picker_pick])

        ancho = self._get_ancho()

        contenido_tab = {
            "clientes": self._tab_clientes,
            "barberos": self._tab_barberos,
            "servicios": self._tab_servicios,
            "citas": self._tab_citas,
            "pagos": self._tab_pagos,
        }.get(self._tab_actual, self._tab_clientes)()

        col_izquierda = ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=16,
            controls=[
                self._build_acciones_rapidas(),
                self._build_tabs(),
                contenido_tab,
            ]
        )

        self._container_principal = ft.Container(
            expand=True,
            width=ancho,
            alignment=ft.alignment.top_center,
            padding=ft.padding.symmetric(horizontal=16),
            content=ft.Row(
                expand=True,
                spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    col_izquierda,
                    self._build_panel_resumen(),
                ]
            )
        )

        user_nombre = self.m.page.session.get("user_nombre") or "Administrador"

        encabezado = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    spacing=2,
                    controls=[
                        ft.Text("Registros", color=color_texto, size=26, weight="bold"),
                        ft.Text(
                            "Gestiona los registros de clientes, barberos, servicios, citas y pagos",
                            color=color_subtitulo, size=13
                        )
                    ]
                ),
                ft.Row(
                    spacing=10,
                    controls=[
                        notificaciones_widget(cantidad=1),
                        usuario_widget(nombre=user_nombre, rol="Admin"),
                    ]
                )
            ]
        )

        self.m.main.controls.extend([
            ft.Container(
                width=ancho,
                padding=ft.padding.symmetric(horizontal=16, vertical=12),
                content=encabezado
            ),
            self._container_principal
        ])
        self.m.page.update()