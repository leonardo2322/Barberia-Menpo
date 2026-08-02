import flet as ft
from datetime import date, datetime, timedelta
from App.views.resizes import VistaBase
from config.barra_acciones import ContainerAccion
from config.botones_app import boton
from config.variables import (
    background_card, background_secundario, color_borde, color_acento, color_texto,
    color_subtitulo, color_exito, color_error, color_info
)


class AgendaView(VistaBase):
    def __init__(self, mediador):
        super().__init__(mediador)
        self._container_principal = None
        self._fecha_actual = date.today()
        self._modo = "dia"  # ✅ dia | semana | mes
        self._date_picker = None
        self._pagina_actual = 1
        self._page_size = 10
        self._texto_busqueda = ""

    def on_resize(self):
        if self._container_principal and self._container_principal.page:
            ancho = self._get_ancho()
            self._container_principal.width = ancho
            self._container_principal.update()

    def _cambiar_dia(self, dias: int):
        self._pagina_actual = 1
        if self._modo == "semana":
            self._fecha_actual += timedelta(weeks=dias)
        elif self._modo == "mes":
            mes = self._fecha_actual.month + dias
            año = self._fecha_actual.year
            while mes > 12:
                mes -= 12
                año += 1
            while mes < 1:
                mes += 12
                año -= 1
            self._fecha_actual = self._fecha_actual.replace(year=año, month=mes, day=1)
        else:
            self._fecha_actual += timedelta(days=dias)
        self.mostrar()

    def _ir_a_hoy(self):
        self._pagina_actual = 1
        self._fecha_actual = date.today()
        self.mostrar()

    def _cambiar_modo(self, modo: str):
        self._pagina_actual = 1
        self._modo = modo
        self.mostrar()

    def _abrir_selector_fecha(self):
        if self._date_picker:
            self.m.page.open(self._date_picker)

    def _on_fecha_elegida(self, e):
        if self._date_picker.value:
            self._pagina_actual = 1
            self._fecha_actual = self._date_picker.value.date()
            self.mostrar()

    # ==========================================
    # RANGOS SEGÚN MODO
    # ==========================================
    def _rango_actual(self):
        """Retorna (desde, hasta) según el modo seleccionado"""
        if self._modo == "semana":
            inicio_semana = self._fecha_actual - timedelta(days=self._fecha_actual.weekday())
            fin_semana = inicio_semana + timedelta(days=6)
            return inicio_semana, fin_semana
        elif self._modo == "mes":
            inicio_mes = self._fecha_actual.replace(day=1)
            if inicio_mes.month == 12:
                fin_mes = inicio_mes.replace(year=inicio_mes.year + 1, month=1, day=1) - timedelta(days=1)
            else:
                fin_mes = inicio_mes.replace(month=inicio_mes.month + 1, day=1) - timedelta(days=1)
            return inicio_mes, fin_mes
        else:
            return self._fecha_actual, self._fecha_actual

    def _etiqueta_periodo(self):
        if self._modo == "semana":
            desde, hasta = self._rango_actual()
            return f"{desde.strftime('%d %b')} — {hasta.strftime('%d %b %Y')}"
        elif self._modo == "mes":
            return self._fecha_actual.strftime("%B %Y").capitalize()
        else:
            return self._fecha_actual.strftime("%A, %d de %B de %Y").capitalize()

    # ==========================================
    # SELECTOR DE MODO (Día / Semana / Mes)
    # ==========================================
    def _selector_modo(self):
        def boton_modo(label, key):
            activo = self._modo == key
            return ft.Container(
                padding=ft.padding.symmetric(horizontal=16, vertical=8),
                border_radius=8,
                bgcolor=color_acento if activo else "transparent",
                on_click=lambda e: self._cambiar_modo(key),
                content=ft.Text(
                    label, size=13,
                    weight="bold" if activo else "normal",
                    color="#111111" if activo else color_subtitulo,
                )
            )

        return ft.Container(
            bgcolor=background_secundario,
            border_radius=10,
            border=ft.border.all(1, color_borde),
            padding=4,
            content=ft.Row(
                spacing=4,
                controls=[
                    boton_modo("Día", "dia"),
                    boton_modo("Semana", "semana"),
                    boton_modo("Mes", "mes"),
                ]
            )
        )

    # ==========================================
    # FILA DE CITA
    # ==========================================
    def _fila_cita(self, cita_id, cliente, telefono, barbero, servicio, fecha_hora, estado, mostrar_fecha=False):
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

        etiqueta_tiempo = (
            fecha_hora.strftime("%d/%m %I:%M %p") if mostrar_fecha
            else fecha_hora.strftime("%I:%M %p")
        )

        from utils.dialogo_editar_cita import abrir_dialogo_editar_cita

        btn_editar = ft.IconButton(
            icon=ft.Icons.EDIT_OUTLINED,
            icon_color=color_acento,
            icon_size=18,
            tooltip="Editar Cita",
            on_click=lambda e: abrir_dialogo_editar_cita(self.m, e, self.m.page, cita_id, reload_callback=lambda: self.mostrar())
        )

        return ft.Container(
            padding=ft.padding.symmetric(horizontal=14, vertical=12),
            border=ft.border.only(bottom=ft.border.BorderSide(0.5, color_borde)),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Container(
                        width=100 if mostrar_fecha else 70,
                        content=ft.Text(etiqueta_tiempo, color=color_acento, size=13, weight="bold"),
                    ),
                    ft.Column(
                        width=170,
                        spacing=1,
                        controls=[
                            ft.Text(cliente, color=color_texto, size=13, weight="bold"),
                            ft.Text(telefono, color=color_subtitulo, size=11),
                        ]
                    ),
                    ft.Text(servicio, color=color_texto, size=12, width=140),
                    ft.Row(
                        width=130,
                        spacing=6,
                        controls=[
                            ft.CircleAvatar(
                                bgcolor="#2A2A2A",
                                radius=14,
                                content=ft.Text(barbero[0] if barbero else "B", color=color_acento, size=12)
                            ),
                            ft.Text(barbero, color=color_texto, size=12)
                        ]
                    ),
                    ft.Row(
                        spacing=4,
                        controls=[
                            menu_estado,
                            btn_editar,
                        ]
                    )
                ]
            )
        )

    def mostrar(self):
        self.m.main.controls.clear()
        self.m._limpiar_containers()
        self.m._restaurar_pickers()

        ancho = self._get_ancho()
        desde, hasta = self._rango_actual()

        # ✅ obtener citas en el rango directamente desde la BD
        try:
            citas_rango = self.m._cita_service.get_by_range(desde, hasta, offset=0, limit=2000)

            # Aplicar filtro de búsqueda de texto si existe
            if self._texto_busqueda:
                txt = self._texto_busqueda.lower()
                citas_rango = [
                    r for r in citas_rango
                    if txt in r[7].lower() or txt in r[8].lower() or txt in r[9].lower()
                ]

            citas_rango.sort(key=lambda r: r[4])
        except Exception as ex:
            print(f"Error cargando agenda: {ex}")
            citas_rango = []

        total_citas = len(citas_rango)
        num_paginas = max(1, (total_citas + self._page_size - 1) // self._page_size)

        if self._pagina_actual > num_paginas:
            self._pagina_actual = num_paginas

        offset = (self._pagina_actual - 1) * self._page_size
        citas_paginadas = citas_rango[offset: offset + self._page_size]

        mostrar_fecha = self._modo != "dia"

        filas = [
            self._fila_cita(
                row[0], row[7], row[10] if len(row) > 10 else "-", row[8], row[9],
                row[4], row[5], mostrar_fecha=mostrar_fecha
            )
            for row in citas_paginadas
        ]

        def cambiar_pag_agenda(nueva_pag):
            self._pagina_actual = min(max(1, nueva_pag), num_paginas)
            self.mostrar()

        disabled_prev = (self._pagina_actual <= 1)
        disabled_next = (self._pagina_actual >= num_paginas)

        btn_prev = ft.ElevatedButton(
            "← Anterior",
            disabled=disabled_prev,
            style=ft.ButtonStyle(
                bgcolor=color_acento if not disabled_prev else "#2A2A2A",
                color="#111111" if not disabled_prev else "#666666",
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            on_click=lambda e: cambiar_pag_agenda(self._pagina_actual - 1)
        )
        btn_next = ft.ElevatedButton(
            "Siguiente →",
            disabled=disabled_next,
            style=ft.ButtonStyle(
                bgcolor=color_acento if not disabled_next else "#2A2A2A",
                color="#111111" if not disabled_next else "#666666",
                shape=ft.RoundedRectangleBorder(radius=8),
            ),
            on_click=lambda e: cambiar_pag_agenda(self._pagina_actual + 1)
        )

        txt_pag = ft.Text(
            f"Página {self._pagina_actual} de {num_paginas}",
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

        tf_buscar = ft.TextField(
            value=self._texto_busqueda,
            hint_text="Buscar cliente o barbero...",
            width=220,
            height=36,
            content_padding=ft.padding.symmetric(horizontal=10, vertical=4),
            text_size=12,
            border_radius=8,
            bgcolor=background_secundario,
            on_change=lambda e: self._on_buscar_change(e.control.value)
        )

        # ✅ DatePicker para saltar directo a una fecha
        self._date_picker = ft.DatePicker(
            first_date=date(2024, 1, 1),
            last_date=date(2030, 12, 31),
            on_change=self._on_fecha_elegida,
        )
        self.m.page.overlay[:] = [
            c for c in self.m.page.overlay
            if not isinstance(c, ft.DatePicker)
        ]
        self.m.page.overlay.append(self._date_picker)
        self.m.page.update()

        es_hoy = self._fecha_actual == date.today() and self._modo == "dia"

        cont_acciones = ContainerAccion(
            h=70,
            botones=[
                boton("← Volver", icon=ft.Icons.ARROW_BACK, w=130,
                      onclick=lambda e: self.m.volver_atras()),
                boton("Nueva Cita", icon=ft.Icons.ADD_CIRCLE, w=150,
                      onclick=lambda e: self.m.manejar_accion("servicios")),
                boton("Buscar fecha", icon=ft.Icons.EVENT, w=150,
                      onclick=lambda e: self._abrir_selector_fecha()),
            ],
            page=self.m.page,
            no_titulo=True
        )
        self.m.registrar_container(cont_acciones)

        # ✅ navegador de período
        navegador_fecha = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.CHEVRON_LEFT,
                            icon_color=color_acento,
                            on_click=lambda e: self._cambiar_dia(-1)
                        ),
                        ft.Column(
                            spacing=0,
                            controls=[
                                ft.Text(self._etiqueta_periodo(), color=color_texto, size=16, weight="bold"),
                                ft.Text("Hoy", color=color_acento, size=11) if es_hoy else ft.Container(),
                            ]
                        ),
                        ft.IconButton(
                            icon=ft.Icons.CHEVRON_RIGHT,
                            icon_color=color_acento,
                            on_click=lambda e: self._cambiar_dia(1)
                        ),
                    ]
                ),
                ft.Row(
                    spacing=10,
                    controls=[
                        self._selector_modo(),
                        ft.ElevatedButton(
                            "Hoy",
                            icon=ft.Icons.TODAY,
                            disabled=es_hoy,
                            style=ft.ButtonStyle(
                                bgcolor=color_acento if not es_hoy else color_borde,
                                color="#111111" if not es_hoy else color_subtitulo,
                                shape=ft.RoundedRectangleBorder(radius=8),
                            ),
                            on_click=lambda e: self._ir_a_hoy()
                        )
                    ]
                )
            ]
        )

        self._container_principal = ft.Container(
            width=ancho,
            padding=ft.padding.symmetric(horizontal=16),
            content=ft.Column(
                spacing=16,
                controls=[
                    navegador_fecha,
                    ft.Container(
                        bgcolor=background_card,
                        border_radius=16,
                        border=ft.border.all(1, color_borde),
                        padding=16,
                        content=ft.Column(
                            spacing=8,
                            controls=[
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Row(
                                            spacing=8,
                                            controls=[
                                                ft.Icon(ft.Icons.CALENDAR_MONTH, color=color_acento, size=18),
                                                ft.Text(
                                                    f"{total_citas} cita(s) programada(s)",
                                                    color=color_texto, size=14, weight="bold"
                                                )
                                            ]
                                        ),
                                        tf_buscar,
                                    ]
                                ),
                                ft.Divider(color=color_borde, height=1),
                                ft.Column(
                                    spacing=0,
                                    controls=(filas + [row_paginacion]) if filas else [
                                        ft.Container(
                                            padding=ft.padding.symmetric(vertical=30),
                                            alignment=ft.alignment.center,
                                            content=ft.Column(
                                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                                spacing=8,
                                                controls=[
                                                    ft.Icon(ft.Icons.EVENT_BUSY, color=color_subtitulo, size=40),
                                                    ft.Text(
                                                        "No hay citas para este período",
                                                        color=color_subtitulo, size=13
                                                    )
                                                ]
                                            )
                                        )
                                    ]
                                )
                            ]
                        )
                    )
                ]
            )
        )

        self.m.main.controls.extend([
            cont_acciones.build(),
            ft.Container(height=12),
            self._container_principal
        ])
        self.m.page.update()

    def _on_buscar_change(self, val: str):
        self._texto_busqueda = val.strip()
        self._pagina_actual = 1
        self.mostrar()