import flet as ft
from App.views.resizes import VistaBase
from config.barra_acciones import ContainerAccion
from config.botones_app import boton
from config.tipografia import texto
from config.variables import (
    background_card, background_secundario, color_borde, color_acento,
    color_texto, color_subtitulo, color_exito, color_error, colors_for_charts
)
from utils.dialogo import dlg_callback
from utils.tablas import DataTableManager

class RegistrarServicioView(VistaBase):
    def __init__(self, mediador):
        super().__init__(mediador)
        self._tabla = None
        self._svc = mediador._servicio_service
        self._periodo_actual = "semana"  # dia | semana | mes | año
        self._barbero_filtro_id = None   # None para todos
        self._container_principal = None

    def _listar(self, offset=0, limit=20):
        items = [
            (
                s.id,
                s.nombre_servicio,
                f"$ {s.precio:,}".replace(",", "."),
                f"{s.tiempo_estimado} min",
                "Disponible" if s.disponible else "No disponible"
            )
            for s in self._svc.get_all(offset, limit)
        ]
        total = self._svc.count()
        return items, total

    def _cambiar_periodo(self, periodo: str):
        self._periodo_actual = periodo
        self.mostrar()

    def _cambiar_barbero_filtro(self, barbero_id):
        self._barbero_filtro_id = barbero_id
        self.mostrar()

    def _selector_periodo(self):
        def boton_periodo(label, key):
            activo = self._periodo_actual == key
            return ft.Container(
                padding=ft.padding.symmetric(horizontal=14, vertical=6),
                border_radius=8,
                bgcolor=color_acento if activo else "transparent",
                on_click=lambda e: self._cambiar_periodo(key),
                content=ft.Text(
                    label, size=12,
                    weight="bold" if activo else "normal",
                    color="#111111" if activo else color_subtitulo,
                )
            )

        return ft.Container(
            bgcolor=background_secundario,
            border_radius=10,
            border=ft.border.all(1, color_borde),
            padding=3,
            content=ft.Row(
                spacing=2,
                controls=[
                    boton_periodo("Día", "dia"),
                    boton_periodo("Semana", "semana"),
                    boton_periodo("Mes", "mes"),
                    boton_periodo("Año", "año"),
                ]
            )
        )

    def _badge_barbero(self, barbero_nombre: str, index: int = 0):
        colores_badge = [color_acento, color_exito, "#2196F3", "#9C27B0", "#FF9800", "#E91E63"]
        col = colores_badge[index % len(colores_badge)]
        inicial = barbero_nombre[0].upper() if barbero_nombre else "B"

        return ft.Container(
            padding=ft.padding.symmetric(horizontal=8, vertical=4),
            border_radius=12,
            bgcolor=ft.Colors.with_opacity(0.15, col),
            border=ft.border.all(1, col),
            content=ft.Row(
                spacing=4,
                controls=[
                    ft.CircleAvatar(
                        bgcolor=col,
                        radius=8,
                        content=ft.Text(inicial, color="#111111", size=9, weight="bold")
                    ),
                    ft.Text(barbero_nombre, color=col, size=11, weight="bold")
                ]
            )
        )

    def _card_barbero_stat(self, info: dict, index: int):
        nombre = info["barbero_nombre"]
        citas = info["citas_atendidas"]
        cortes_dia = info["cortes_por_dia"]
        tot_dia = info["total_dia"]
        tot_sem = info["total_semana"]
        tot_mes = info["total_mes"]
        tot_año = info["total_año"]

        color_item = colors_for_charts.get(str(index % 6), color_acento)

        return ft.Container(
            expand=True,
            bgcolor=background_card,
            border_radius=14,
            border=ft.border.all(1, color_borde),
            padding=16,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Icon(ft.Icons.CONTENT_CUT, color=color_item, size=18),
                                    ft.Text(nombre, color=color_texto, size=15, weight="bold"),
                                ]
                            ),
                            ft.Container(
                                padding=ft.padding.symmetric(horizontal=8, vertical=3),
                                border_radius=6,
                                bgcolor=ft.Colors.with_opacity(0.15, color_item),
                                content=ft.Text(f"{citas} cita(s)", color=color_item, size=11, weight="bold")
                            )
                        ]
                    ),
                    ft.Divider(color=color_borde, height=1),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("Cortes / día", color=color_subtitulo, size=11),
                                    ft.Text(f"{cortes_dia}", color=color_texto, size=14, weight="bold"),
                                ]
                            ),
                            ft.Column(
                                spacing=2,
                                horizontal_alignment=ft.CrossAxisAlignment.END,
                                controls=[
                                    ft.Text("Día", color=color_subtitulo, size=10),
                                    ft.Text(f"$ {tot_dia:,}".replace(",", "."), color=color_exito, size=12, weight="bold"),
                                ]
                            ),
                            ft.Column(
                                spacing=2,
                                horizontal_alignment=ft.CrossAxisAlignment.END,
                                controls=[
                                    ft.Text("Semana", color=color_subtitulo, size=10),
                                    ft.Text(f"$ {tot_sem:,}".replace(",", "."), color=color_acento, size=12, weight="bold"),
                                ]
                            ),
                        ]
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("Mes", color=color_subtitulo, size=10),
                                    ft.Text(f"$ {tot_mes:,}".replace(",", "."), color=color_texto, size=12, weight="bold"),
                                ]
                            ),
                            ft.Column(
                                spacing=2,
                                horizontal_alignment=ft.CrossAxisAlignment.END,
                                controls=[
                                    ft.Text("Año", color=color_subtitulo, size=10),
                                    ft.Text(f"$ {tot_año:,}".replace(",", "."), color=color_subtitulo, size=12, weight="bold"),
                                ]
                            ),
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

        # Obtener barberos para el filtro
        try:
            barberos_list = self.m._barbero_service.get_all(offset=0, limit=100)
        except Exception:
            barberos_list = []

        opts_barberos = [ft.dropdown.Option(key="todos", text="Todos los barberos")] + [
            ft.dropdown.Option(key=str(b.id), text=b.nombre) for b in barberos_list
        ]

        dd_barbero_filtro = ft.Dropdown(
            width=200,
            content_padding=ft.padding.symmetric(horizontal=10, vertical=4),
            text_size=12,
            value=str(self._barbero_filtro_id) if self._barbero_filtro_id else "todos",
            options=opts_barberos,
            on_change=lambda e: self._cambiar_barbero_filtro(
                int(dd_barbero_filtro.value) if dd_barbero_filtro.value != "todos" else None
            )
        )

        # Cargar datos estadísticos por barbero y servicio
        try:
            stats = self._svc.get_estadisticas_barberos(
                periodo=self._periodo_actual,
                barbero_id=self._barbero_filtro_id
            )
            resumen_barberos = stats.get("resumen_barberos", [])
            servicios_agrupados = stats.get("servicios_agrupados", [])
        except Exception as ex:
            print(f"Error estadísticas servicio: {ex}")
            resumen_barberos = []
            servicios_agrupados = []

        # Inicializar tabla de servicios si no existe
        if self._tabla is None:
            self._tabla = DataTableManager(
                main=self.m.main,
                dlg=self.m.show_dlg,
                page=self.m.page,
                listar=self._listar
            )
            self._tabla.render_with_pagination(
                head_table="servicios",
                table_items=["id", "nombre", "precio", "tiempo", "estado"],
                page_size=10,
                services={"servicios": self._svc}
            )
        else:
            self._tabla._load_page("servicios", page=self._tabla.current_page, page_size=self._tabla.page_size)

        # Formulario para nuevo servicio
        form_nombre = ft.TextField(label="Nombre del servicio", hint_text="Ej: Corte clásico")
        form_precio = ft.TextField(label="Precio (COP)", hint_text="Ej: 25000", keyboard_type=ft.KeyboardType.NUMBER)
        form_tiempo = ft.TextField(label="Tiempo estimado (minutos)", hint_text="Ej: 30", keyboard_type=ft.KeyboardType.NUMBER)
        form_disponible = ft.Switch(label="Disponible", value=True)

        def guardar(e):
            if not form_nombre.value or not form_precio.value:
                dlg_callback(
                    self.m, e, self.m.page,
                    "Campos incompletos",
                    texto("Nombre y precio son obligatorios", color=color_error),
                    win_height=100,
                    icon=ft.Icons.WARNING
                )
                return
            try:
                self._svc.create(
                    nombre_servicio=form_nombre.value.strip(),
                    precio=int(form_precio.value.strip()),
                    tiempo_estimado=int(form_tiempo.value.strip()) if form_tiempo.value else 30,
                    disponible=form_disponible.value
                )
                form_nombre.value = ""
                form_precio.value = ""
                form_tiempo.value = ""
                form_disponible.value = True
                self._tabla._load_page("servicios", page=1, page_size=10)
                self.mostrar()
                dlg_callback(
                    self.m, e, self.m.page,
                    "Servicio creado",
                    texto("Servicio agregado exitosamente", color=color_exito),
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

        form_col = ft.Column(
            controls=[form_nombre, form_precio, form_tiempo, form_disponible],
            spacing=10
        )

        cont_acciones = ContainerAccion(
            h=70,
            botones=[
                boton("← Volver", icon=ft.Icons.ARROW_BACK, w=130, onclick=lambda e: self.m.volver_atras()),
                boton("Nuevo Servicio", icon=ft.Icons.ADD_CIRCLE, w=160,
                      onclick=lambda e: dlg_callback(
                          self.m, e, self.m.page,
                          "Nuevo Servicio",
                          form_col,
                          win_height=320,
                          icon=ft.Icons.CONTENT_CUT,
                          color_icon=color_acento,
                          action_def=guardar
                      )),
            ],
            page=self.m.page,
            no_titulo=True
        )
        self.m.registrar_container(cont_acciones)

        # Encabezado con título y filtros
        encabezado = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    spacing=2,
                    controls=[
                        ft.Text("Servicios & Desempeño por Barbero", color=color_texto, size=20, weight="bold"),
                        ft.Text("Métricas de rendimiento por barbero y catálogo de servicios", color=color_subtitulo, size=12)
                    ]
                ),
                ft.Row(
                    spacing=8,
                    controls=[
                        dd_barbero_filtro,
                        self._selector_periodo(),
                    ]
                )
            ]
        )

        # Cards de barberos
        cards_barberos = ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                self._card_barbero_stat(b_info, i)
                for i, b_info in enumerate(resumen_barberos)
            ] if resumen_barberos else [
                ft.Container(
                    padding=20,
                    content=ft.Text("No hay datos registrados para el período o barbero seleccionado", color=color_subtitulo, size=13)
                )
            ]
        )

        # Filas agrupadas por barbero y servicio
        filas_agrupadas_ui = []
        for i, item in enumerate(servicios_agrupados):
            b_nombre = item["barbero_nombre"]
            s_nombre = item["servicio_nombre"]
            veces = item["veces"]
            dinero = item["total_dinero"]

            filas_agrupadas_ui.append(
                ft.Container(
                    padding=ft.padding.symmetric(horizontal=14, vertical=10),
                    border=ft.border.only(bottom=ft.border.BorderSide(0.5, color_borde)),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=10,
                                controls=[
                                    self._badge_barbero(b_nombre, i),
                                    ft.Text(f"— {s_nombre}", color=color_texto, size=13, weight="bold")
                                ]
                            ),
                            ft.Row(
                                spacing=16,
                                controls=[
                                    ft.Text(f"{veces} vez(ces)", color=color_subtitulo, size=12),
                                    ft.Text(f"$ {dinero:,}".replace(",", "."), color=color_acento, size=13, weight="bold")
                                ]
                            )
                        ]
                    )
                )
            )

        panel_agrupado = ft.Container(
            bgcolor=background_card,
            border_radius=16,
            border=ft.border.all(1, color_borde),
            padding=16,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Icon(ft.Icons.BAR_CHART, color=color_acento, size=18),
                            ft.Text("Servicios realizados por Barbero", color=color_texto, size=15, weight="bold")
                        ]
                    ),
                    ft.Divider(color=color_borde, height=1),
                    ft.Column(
                        spacing=0,
                        controls=filas_agrupadas_ui if filas_agrupadas_ui else [
                            ft.Container(
                                padding=16,
                                alignment=ft.alignment.center,
                                content=ft.Text("Sin registros agrupados en este período", color=color_subtitulo, size=13)
                            )
                        ]
                    )
                ]
            )
        )

        seccion_crud = ft.Container(
            bgcolor=background_card,
            border_radius=16,
            border=ft.border.all(1, color_borde),
            padding=16,
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Icon(ft.Icons.LIST_ALT, color=color_acento, size=18),
                                    ft.Text("Catálogo de Servicios", color=color_texto, size=15, weight="bold")
                                ]
                            ),
                            ft.ElevatedButton(
                                "+ Nuevo servicio",
                                icon=ft.Icons.ADD,
                                style=ft.ButtonStyle(
                                    bgcolor=color_acento,
                                    color="#111111",
                                    shape=ft.RoundedRectangleBorder(radius=8),
                                ),
                                on_click=lambda e: dlg_callback(
                                    self.m, e, self.m.page,
                                    "Nuevo Servicio",
                                    form_col,
                                    win_height=320,
                                    icon=ft.Icons.CONTENT_CUT,
                                    color_icon=color_acento,
                                    action_def=guardar
                                )
                            )
                        ]
                    ),
                    self._tabla
                ]
            )
        )

        self._container_principal = ft.Container(
            width=ancho,
            padding=ft.padding.symmetric(horizontal=16),
            content=ft.Column(
                spacing=16,
                controls=[
                    encabezado,
                    cards_barberos,
                    panel_agrupado,
                    seccion_crud,
                ]
            )
        )

        self.m.main.controls.extend([
            cont_acciones.build(),
            ft.Container(height=12),
            self._container_principal
        ])
        self.m.page.update()

    def on_resize(self):
        if self._container_principal and self._container_principal.page:
            try:
                self._container_principal.width = self._get_ancho()
                self._container_principal.update()
            except Exception:
                pass