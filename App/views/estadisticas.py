import flet as ft
from App.views.resizes import VistaBase
from config.barra_acciones import ContainerAccion
from config.botones_app import boton
from config.variables import (
    background_card, background_secundario, color_borde, color_acento, color_texto,
    color_subtitulo, color_exito, color_error, color_info,
    colors_for_charts
)


class EstadisticasView(VistaBase):
    def __init__(self, mediador):
        super().__init__(mediador)
        self.svc = mediador._estadistica_service
        self._container_principal = None
        self._periodo_actual = "semana"  # ✅ semana | mes | año
        self._top_clientes_limite = 3    # ✅ por defecto Top 3 (máximo 15)

    def on_resize(self):
        if self._container_principal and self._container_principal.page:
            ancho = self._get_ancho()
            self._container_principal.width = ancho
            self._container_principal.update()

    def _cambiar_periodo(self, periodo: str):
        self._periodo_actual = periodo
        self.mostrar()

    # ==========================================
    # SELECTOR DE PERÍODO
    # ==========================================
    def _selector_periodo(self):
        def boton_periodo(label, key):
            activo = self._periodo_actual == key
            return ft.Container(
                padding=ft.padding.symmetric(horizontal=18, vertical=8),
                border_radius=8,
                bgcolor=color_acento if activo else "transparent",
                on_click=lambda e: self._cambiar_periodo(key),
                content=ft.Text(
                    label,
                    size=13,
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
                    boton_periodo("Semana", "semana"),
                    boton_periodo("Mes", "mes"),
                    boton_periodo("Año", "año"),
                ]
            )
        )

    # ==========================================
    # CARDS RESUMEN
    # ==========================================
    def _card_resumen(self, titulo, valor, icon, color=color_acento):
        return ft.Container(
            expand=True,
            height=110,
            bgcolor=background_card,
            border_radius=14,
            border=ft.border.all(1, color_borde),
            padding=16,
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Icon(icon, color=color, size=18),
                            ft.Text(titulo, color=color_subtitulo, size=12)
                        ]
                    ),
                    ft.Text(str(valor), color=color, size=26, weight="bold")
                ]
            )
        )

    # ==========================================
    # GRÁFICO DE BARRAS — Ingresos por período
    # ==========================================
    def _grafico_ingresos(self, datos: list):
        max_valor = max([v for _, v in datos], default=1) or 1

        grupos = []
        for i, (etiqueta, valor) in enumerate(datos):
            grupos.append(
                ft.BarChartGroup(
                    x=i,
                    bar_rods=[
                        ft.BarChartRod(
                            from_y=0,
                            to_y=valor,
                            width=26,
                            color=color_acento,
                            tooltip=f"$ {valor:,.0f}".replace(",", "."),
                            border_radius=6,
                        )
                    ]
                )
            )

        chart = ft.BarChart(
            bar_groups=grupos,
            border=ft.border.all(0, "transparent"),
            left_axis=ft.ChartAxis(
                labels_size=40,
                title=ft.Text("Ingresos ($)", color=color_subtitulo, size=11),
                title_size=20,
            ),
            bottom_axis=ft.ChartAxis(
                labels=[
                    ft.ChartAxisLabel(
                        value=i,
                        label=ft.Text(etiqueta, color=color_subtitulo, size=11)
                    ) for i, (etiqueta, _) in enumerate(datos)
                ],
                labels_size=32,
            ),
            horizontal_grid_lines=ft.ChartGridLines(
                color=color_borde, width=1, dash_pattern=[3, 3]
            ),
            tooltip_bgcolor=ft.Colors.with_opacity(0.9, "#2A2200"),
            max_y=max_valor * 1.2,
            interactive=True,
            expand=True,
        )

        titulo_periodo = {
            "semana": "últimos 7 días",
            "mes": "últimas 4 semanas",
            "año": "últimos 12 meses",
        }.get(self._periodo_actual, "últimos 7 días")

        return ft.Container(
            bgcolor=background_card,
            border_radius=16,
            border=ft.border.all(1, color_borde),
            padding=20,
            height=340,
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Icon(ft.Icons.BAR_CHART, color=color_acento, size=18),
                            ft.Text(f"Ingresos — {titulo_periodo}", color=color_texto, size=15, weight="bold")
                        ]
                    ),
                    ft.Container(content=chart, expand=True, padding=ft.padding.only(top=8)),
                ]
            )
        )

    # ==========================================
    # GRÁFICO DE PASTEL — Citas por estado
    # ==========================================
    def _grafico_estados(self, datos: list):
        colores_estado = {
            "Confirmada": color_exito,
            "Pendiente": color_info,
            "Cancelada": color_error,
        }
        total = sum(v for _, v in datos) or 1

        secciones = []
        leyenda = []
        for i, (estado, cantidad) in enumerate(datos):
            color = colores_estado.get(estado, colors_for_charts.get(str(i), color_acento))
            porcentaje = (cantidad / total) * 100
            secciones.append(
                ft.PieChartSection(
                    value=cantidad,
                    title=f"{porcentaje:.0f}%",
                    color=color,
                    radius=60,
                    title_style=ft.TextStyle(
                        size=12, color="#111111", weight=ft.FontWeight.BOLD
                    ),
                )
            )
            leyenda.append(
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.Container(width=10, height=10, bgcolor=color, border_radius=3),
                        ft.Text(f"{estado} ({cantidad})", color=color_texto, size=12),
                    ]
                )
            )

        chart = ft.PieChart(
            sections=secciones,
            sections_space=2,
            center_space_radius=40,
            expand=True,
        )

        return ft.Container(
            bgcolor=background_card,
            border_radius=16,
            border=ft.border.all(1, color_borde),
            padding=20,
            height=340,
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Icon(ft.Icons.PIE_CHART, color=color_acento, size=18),
                            ft.Text("Citas por estado", color=color_texto, size=15, weight="bold")
                        ]
                    ),
                    ft.Row(
                        expand=True,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Container(content=chart, expand=True, height=220),
                            ft.Column(spacing=10, controls=leyenda),
                        ]
                    ) if datos else ft.Text("Sin datos en este período", color=color_subtitulo, size=12)
                ]
            )
        )

    # ==========================================
    # RANKING
    def _ranking(self, titulo: str, icon, datos: list):
        valores = []
        for d in datos:
            if isinstance(d, (tuple, list)):
                if len(d) >= 2:
                    valores.append(d[1])
                elif len(d) == 1:
                    valores.append(d[0])
            elif isinstance(d, (int, float)):
                valores.append(d)

        max_valor = max(valores, default=1) or 1

        filas = []
        for i, item in enumerate(datos):
            color = colors_for_charts.get(str(i % 6), color_acento)
            if isinstance(item, (tuple, list)):
                if len(item) == 3:
                    nombre = f"{item[0]} — $ {item[2]:,}".replace(",", ".")
                    cantidad = item[1]
                elif len(item) == 2:
                    nombre = str(item[0])
                    cantidad = item[1]
                else:
                    nombre = str(item[0])
                    cantidad = 0
            else:
                nombre = str(item)
                cantidad = 0

            porcentaje = (cantidad / max_valor) * 100 if max_valor > 0 else 0
            filas.append(
                ft.Column(
                    spacing=4,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text(str(nombre), color=color_texto, size=12),
                                ft.Text(f"{cantidad} cita(s)", color=color_acento, size=12, weight="bold"),
                            ]
                        ),
                        ft.Stack(
                            controls=[
                                ft.Container(height=8, border_radius=4, bgcolor=color_borde, expand=True),
                                ft.Container(
                                    height=8, border_radius=4, bgcolor=color,
                                    width=max(porcentaje * 2.2, 10),
                                )
                            ]
                        )
                    ]
                )
            )

        return ft.Container(
            bgcolor=background_card,
            border_radius=16,
            border=ft.border.all(1, color_borde),
            padding=20,
            content=ft.Column(
                spacing=14,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Icon(icon, color=color_acento, size=18),
                            ft.Text(titulo, color=color_texto, size=15, weight="bold")
                        ]
                    ),
                    ft.Column(spacing=14, controls=filas) if filas else
                    ft.Text("Sin datos en este período", color=color_subtitulo, size=12)
                ]
            )
        )

    def _card_ingresos_metodos(self, ing_detallados: dict):
        tot_act = ing_detallados.get("total_actual", 0)
        pct_var = ing_detallados.get("variacion_pct", 0.0)
        por_met = ing_detallados.get("por_metodo", {})

        color_var = color_exito if pct_var >= 0 else color_error
        simbolo_var = "▲" if pct_var >= 0 else "▼"

        return ft.Container(
            bgcolor=background_card,
            border_radius=16,
            border=ft.border.all(1, color_borde),
            padding=20,
            expand=True,
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row([
                                ft.Icon(ft.Icons.ACCOUNT_BALANCE_WALLET, color=color_acento, size=18),
                                ft.Text("Desglose de Ingresos", color=color_texto, size=15, weight="bold")
                            ]),
                            ft.Container(
                                padding=ft.padding.symmetric(horizontal=8, vertical=4),
                                border_radius=8,
                                bgcolor=ft.Colors.with_opacity(0.15, color_var),
                                content=ft.Text(f"{simbolo_var} {abs(pct_var)}% vs anterior", color=color_var, size=11, weight="bold")
                            )
                        ]
                    ),
                    ft.Divider(color=color_borde, height=1),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_AROUND,
                        controls=[
                            ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=2,
                                controls=[
                                    ft.Text("💵 Efectivo", color=color_subtitulo, size=11),
                                    ft.Text(f"$ {por_met.get('efectivo', 0):,}".replace(",", "."), color=color_acento, size=14, weight="bold")
                                ]
                            ),
                            ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=2,
                                controls=[
                                    ft.Text("💳 Tarjeta", color=color_subtitulo, size=11),
                                    ft.Text(f"$ {por_met.get('tarjeta', 0):,}".replace(",", "."), color=color_exito, size=14, weight="bold")
                                ]
                            ),
                            ft.Column(
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=2,
                                controls=[
                                    ft.Text("📱 Transferencia", color=color_subtitulo, size=11),
                                    ft.Text(f"$ {por_met.get('transferencia', 0):,}".replace(",", "."), color=color_texto, size=14, weight="bold")
                                ]
                            ),
                        ]
                    )
                ]
            )
        )

    def _card_cliente_top(self, cf_data: list):
        tf_limite = ft.TextField(
            value=str(self._top_clientes_limite),
            width=55,
            height=32,
            content_padding=ft.padding.symmetric(horizontal=6, vertical=2),
            text_size=12,
            keyboard_type=ft.KeyboardType.NUMBER,
            text_align=ft.TextAlign.CENTER,
        )

        def cambiar_limite(e):
            val_str = tf_limite.value.strip()
            if val_str.isdigit():
                val = int(val_str)
                if val < 1:
                    val = 1
                elif val > 15:
                    val = 15
                self._top_clientes_limite = val
                tf_limite.value = str(val)
                self.mostrar()

        tf_limite.on_submit = cambiar_limite

        if not cf_data:
            return ft.Container(
                bgcolor=background_card,
                border_radius=16,
                border=ft.border.all(1, color_borde),
                padding=20,
                expand=True,
                content=ft.Column(
                    spacing=12,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Row(
                                    spacing=8,
                                    controls=[
                                        ft.Icon(ft.Icons.EMOJI_EVENTS, color=color_acento, size=18),
                                        ft.Text(f"Top Clientes Más Frecuentes", color=color_texto, size=15, weight="bold")
                                    ]
                                ),
                                ft.Row(
                                    spacing=6,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    controls=[
                                        ft.Text("Top N:", color=color_subtitulo, size=11),
                                        tf_limite,
                                        ft.Text("(máx 15)", color=color_subtitulo, size=10),
                                    ]
                                )
                            ]
                        ),
                        ft.Text("Sin datos de clientes en este período", color=color_subtitulo, size=12)
                    ]
                )
            )

        iconos_posicion = ["🥇 Top #1", "🥈 Top #2", "🥉 Top #3"]
        colores_posicion = [color_acento, color_exito, "#2196F3"]

        items_ui = []
        for i, info in enumerate(cf_data):
            pos_label = iconos_posicion[i] if i < len(iconos_posicion) else f"#{i+1}"
            pos_col = colores_posicion[i] if i < len(colores_posicion) else color_subtitulo

            items_ui.append(
                ft.Container(
                    bgcolor="#1A1A1A",
                    border_radius=10,
                    border=ft.border.all(1, color_borde),
                    padding=10,
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Row(
                                        spacing=6,
                                        controls=[
                                            ft.Text(info["nombre"], color=color_texto, size=13, weight="bold"),
                                            ft.Text(f"({info['telefono']})", color=color_subtitulo, size=10),
                                        ]
                                    ),
                                    ft.Container(
                                        padding=ft.padding.symmetric(horizontal=6, vertical=2),
                                        border_radius=6,
                                        bgcolor=ft.Colors.with_opacity(0.15, pos_col),
                                        content=ft.Text(pos_label, color=pos_col, size=10, weight="bold")
                                    )
                                ]
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                controls=[
                                    ft.Text(f"✂️ {info['citas_periodo']} cita(s)", color=pos_col, size=11, weight="bold"),
                                    ft.Text(f"📅 {info['semanas_asistidas']} sem(s)", color=color_texto, size=11),
                                    ft.Text(f"🗓️ {info['meses_asistidos']} mes(es)", color=color_subtitulo, size=11),
                                    ft.Text(f"💰 $ {info['total_dinero']:,}".replace(",", "."), color=color_exito, size=11, weight="bold"),
                                ]
                            ),
                            ft.Text(f"Cliente registrado desde el año {info['ano_registro']}", color=color_subtitulo, size=9)
                        ]
                    )
                )
            )

        return ft.Container(
            bgcolor=background_card,
            border_radius=16,
            border=ft.border.all(1, color_borde),
            padding=16,
            expand=True,
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Icon(ft.Icons.EMOJI_EVENTS, color=color_acento, size=18),
                                    ft.Text(f"Top {len(cf_data)} Clientes Más Frecuentes", color=color_texto, size=15, weight="bold")
                                ]
                            ),
                            ft.Row(
                                spacing=6,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text("Top N:", color=color_subtitulo, size=11),
                                    tf_limite,
                                    ft.Text("(máx 15)", color=color_subtitulo, size=10),
                                ]
                            )
                        ]
                    ),
                    ft.Column(spacing=8, controls=items_ui)
                ]
            )
        )

    # ==========================================
    # MOSTRAR
    # ==========================================
    def mostrar(self):
        self.m.main.controls.clear()
        self.m._limpiar_containers()
        self.m._restaurar_pickers()

        periodo = self._periodo_actual

        try:
            resumen = self.svc.resumen_general(periodo)
            ingresos = self.svc.ingresos_por_periodo(periodo)
            estados = self.svc.citas_por_estado(periodo)
            top_servicios = self.svc.servicios_top_detallados(periodo) if hasattr(self.svc, 'servicios_top_detallados') else self.svc.servicios_mas_solicitados(periodo)
            top_barberos = self.svc.barberos_mas_solicitados(periodo)
            ing_detallados = self.svc.ingresos_detallados(periodo) if hasattr(self.svc, 'ingresos_detallados') else {}
            cf_data = self.svc.clientes_frecuentes(periodo, limite=self._top_clientes_limite) if hasattr(self.svc, 'clientes_frecuentes') else []
        except Exception as ex:
            print(f"Error cargando estadísticas: {ex}")
            resumen = {"total_citas": 0, "total_ingresos": 0, "total_confirmadas": 0, "total_canceladas": 0}
            ingresos, estados, top_servicios, top_barberos = [], [], [], []
            ing_detallados, cf_data = {}, []

        ancho = self._get_ancho()

        cont_acciones = ContainerAccion(
            h=70,
            botones=[
                boton("← Volver", icon=ft.Icons.ARROW_BACK, w=130,
                      onclick=lambda e: self.m.volver_atras()),
            ],
            page=self.m.page,
            no_titulo=True
        )
        self.m.registrar_container(cont_acciones)

        # ✅ encabezado con selector de período
        encabezado = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text("Estadísticas & Análisis Detallado", color=color_texto, size=20, weight="bold"),
                self._selector_periodo(),
            ]
        )

        self._container_principal = ft.Container(
            width=ancho,
            padding=ft.padding.symmetric(horizontal=16),
            content=ft.Column(
                spacing=12,
                controls=[
                    encabezado,
                    ft.Row(
                        spacing=12,
                        controls=[
                            self._card_resumen(
                                "Total Citas", resumen["total_citas"],
                                ft.Icons.CALENDAR_MONTH
                            ),
                            self._card_resumen(
                                "Ingresos Totales",
                                f"$ {resumen['total_ingresos']:,}".replace(",", "."),
                                ft.Icons.PAID
                            ),
                            self._card_resumen(
                                "Confirmadas", resumen["total_confirmadas"],
                                ft.Icons.CHECK_CIRCLE, color_exito
                            ),
                            self._card_resumen(
                                "Canceladas", resumen["total_canceladas"],
                                ft.Icons.CANCEL, color_error
                            ),
                        ]
                    ),
                    ft.Row(
                        spacing=12,
                        controls=[
                            self._card_ingresos_metodos(ing_detallados),
                            self._card_cliente_top(cf_data),
                        ]
                    ),
                    ft.Row(
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                        controls=[
                            ft.Container(expand=2, content=self._grafico_ingresos(ingresos)),
                            ft.Container(expand=1, content=self._grafico_estados(estados)),
                        ]
                    ),
                    ft.Row(
                        spacing=12,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                        controls=[
                            ft.Container(
                                expand=1,
                                content=self._ranking(
                                    "Servicios más solicitados",
                                    ft.Icons.CONTENT_CUT,
                                    top_servicios
                                )
                            ),
                            ft.Container(
                                expand=1,
                                content=self._ranking(
                                    "Barberos más solicitados",
                                    ft.Icons.PERSON,
                                    top_barberos
                                )
                            ),
                        ]
                    ),
                ]
            )
        )

        self.m.main.controls.extend([
            cont_acciones.build(),
            ft.Container(height=12),
            self._container_principal
        ])
        self.m.page.update()