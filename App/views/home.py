import flet as ft
import traceback
from flet import (
    Container, MainAxisAlignment, Row, Icons,
    Column, CrossAxisAlignment, padding, ResponsiveRow
)
from config.tipografia import texto
from config.barra_acciones import ContainerAccion
from config.botones_app import boton
from UI.cards_home import card_structure
from UI.tablas.tabla_agenda import tabla_mostrarios
from UI.tablas.cont_fila_citas import fila_cita, fila_actividad
from UI.accion_rapida import acciones_rapidas
from App.views.resizes import VistaBase

class HomeView(VistaBase):
    def __init__(self, mediador, home_services=None, *args, **kwargs):
        super().__init__(mediador)
        self.m = mediador
        self.svc = home_services
        self._container_principal = None

    def _cargar_datos(self):
        print("📊 [HOME_VIEW] Cargando datos del servicio Home...")
        if self.svc is None:
            print("⚠️ [HOME_VIEW] Servicio home_services es None.")
            return {
                "citas_hoy": 0,
                "clientes_hoy": 0,
                "barberos_activos": 0,
                "ingresos_hoy": 0,
                "agenda": [],
                "actividad": []
            }
        try:
            datos = {
                "citas_hoy": self.svc.citas_hoy(),
                "clientes_hoy": self.svc.clientes_hoy(),
                "barberos_activos": self.svc.barberos_activos(),
                "ingresos_hoy": self.svc.ingresos_hoy(),
                "agenda": self.svc.agenda_hoy(),
                "actividad": self.svc.actividad_reciente()
            }
            print(f"✅ [HOME_VIEW] Datos cargados exitosamente: Citas Hoy={datos['citas_hoy']}, Clientes={datos['clientes_hoy']}")
            return datos
        except Exception as ex:
            print("❌ [ERROR CARGAR DATOS HOME]:")
            traceback.print_exc()
            return {
                "citas_hoy": 0,
                "clientes_hoy": 0,
                "barberos_activos": 0,
                "ingresos_hoy": 0,
                "agenda": [],
                "actividad": []
            }

    def on_resize(self):
        if self._container_principal and self._container_principal.page:
            try:
                self._container_principal.width = self._get_ancho()
                self._container_principal.update()
            except Exception as ex:
                print("❌ [ERROR HOME ON_RESIZE]:")
                traceback.print_exc()

    def mostrar(self):
        print("🖥️ [HOME_VIEW] Renderizando HomeView...")
        try:
            self.m.main.controls.clear()
            self.m._limpiar_containers()

            datos = self._cargar_datos()
            ancho = self._get_ancho()

            contenedor_acciones = ContainerAccion(
                h=70,
                botones=[
                    texto("Bienvenido a la Barbería Menpo", tipo="titulo"),
                    boton("Agendar Cita", icon="visibility", w=150,
                          onclick=lambda e: self.m.manejar_accion("servicios")),
                    boton("Ver Agenda", icon="calendar_month", w=140,
                          onclick=lambda e: self.m.manejar_accion("agenda")),
                    boton("Crear Servicio", icon=Icons.ADD_CIRCLE, w=150,
                          onclick=lambda e: self.m.manejar_accion("registro_servicio")),
                ],
                page=self.m.page,
                no_titulo=True
            )

            cards_row = ResponsiveRow(
                spacing=12,
                controls=[
                    Container(
                        col={"xs": 12, "sm": 6, "lg": 3},
                        content=card_structure("Citas Hoy", str(datos["citas_hoy"]), "", icon=Icons.CALENDAR_MONTH)
                    ),
                    Container(
                        col={"xs": 12, "sm": 6, "lg": 3},
                        content=card_structure("Clientes Hoy", str(datos["clientes_hoy"]), "", icon=Icons.GROUP)
                    ),
                    Container(
                        col={"xs": 12, "sm": 6, "lg": 3},
                        content=card_structure("Barberos Activos", str(datos["barberos_activos"]), "", icon=Icons.EVENT_SEAT)
                    ),
                    Container(
                        col={"xs": 12, "sm": 6, "lg": 3},
                        content=card_structure("Ingresos Hoy", f"$ {datos['ingresos_hoy']:,}".replace(",", "."), "", icon=Icons.PAID)
                    ),
                ]
            )

            col_agenda = Container(
                col={"xs": 12, "lg": 8},
                content=Column(
                    spacing=12,
                    controls=[
                        tabla_mostrarios(
                            datos["agenda"],
                            titulo="Agenda de Hoy",
                            fila=fila_cita,
                            icono_cabecera=Icons.CALENDAR_MONTH,
                            titulo_boton_cabecera="Ver calendario",
                            altura=320,
                        ),
                        acciones_rapidas(mediador=self.m),
                    ]
                )
            )

            col_actividad = Container(
                col={"xs": 12, "lg": 4},
                content=Column(
                    spacing=12,
                    controls=[
                        tabla_mostrarios(
                            datos["actividad"],
                            titulo="Actividad Reciente",
                            icono_cabecera=Icons.HISTORY,
                            titulo_boton_cabecera="Ver todo",
                            fila=fila_actividad,
                            altura=270,
                        ),
                    ]
                )
            )

            grid_contenido = ResponsiveRow(
                spacing=12,
                vertical_alignment=CrossAxisAlignment.START,
                controls=[col_agenda, col_actividad]
            )

            self._container_principal = Container(
                width=ancho,
                padding=padding.symmetric(horizontal=16),
                content=Column(
                    spacing=16,
                    controls=[
                        cards_row,
                        grid_contenido
                    ]
                )
            )

            self.m.main.controls.extend([
                contenedor_acciones.build(),
                Container(height=12),
                self._container_principal
            ])

            self.m.registrar_container(contenedor_acciones)
            self.m.registrar_home_view(self)
            self.m.page.update()
            print("✅ [HOME_VIEW] HomeView renderizada en pantalla.")
        except Exception as ex:
            print("❌ [ERROR MOSTRAR HOME_VIEW]:")
            traceback.print_exc()