import flet as ft
import traceback
from pathlib import Path
from config.barra_acciones import ContainerAccion
from config.botones_app import boton
from config.tipografia import texto
from config.form_data import usuario
from UI.base_forms import FormularioBase
from utils.dialogo import dlg_callback
from services.base_services import Base_services
from models.model import Usuario
from db.Base_model import Base_Model
from utils.tablas import DataTableManager
from config.variables import color_exito, color_error

BASE_DIR = Path(__file__).resolve().parent.parent

class MediadorPrincipal:
    def __init__(self, main, page, event_bus, dlg=None):
        self._CONFIG_PATH = BASE_DIR / "config/config_file.json"
        self.main = main
        self.page = page
        self.show_dlg = dlg
        self.accion_actual = None
        self._accion_anterior = None
        self._vista_actual = None
        self.nav_ref = None

        from services.cliente_service import ClienteService
        from services.barbero_service import BarberoService
        from services.cita_service import CitaService
        from services.pago_service import PagoService
        from services.servicio_service import ServicioService
        from services.estadistica_services import EstadisticaService
        from services.home_services import HomeServices

        from App.views.home import HomeView
        from App.views.agenda import AgendaView
        from App.views.agendar_cita import AgendarCitaView
        from App.views.registrar_cliente import RegistrarClienteView
        from App.views.registrar_barbero import RegistrarBarberoView
        from App.views.registrar_pago import RegistrarPagoView
        from App.views.registrar_servicio import RegistrarServicioView
        from App.views.registros_completos import RegistrosView
        from App.views.estadisticas import EstadisticasView

        from services.backup_service import BackupService

        self._cliente_service = ClienteService()
        self._barbero_service = BarberoService()
        self._cita_service = CitaService()
        self._pago_service = PagoService()
        self._servicio_service = ServicioService()
        self._estadistica_service = EstadisticaService()
        self._home_services = HomeServices()
        self._backup_service = BackupService()

        self.home_view = HomeView(self, self._home_services)
        self.agenda_view = AgendaView(self)
        self.agendar_cita_view = AgendarCitaView(self)
        self.registrar_cliente_view = RegistrarClienteView(self)
        self.registrar_barbero_view = RegistrarBarberoView(self)
        self.registrar_pago_view = RegistrarPagoView(self)
        self.registrar_servicio_view = RegistrarServicioView(self)
        self.registros_view = RegistrosView(self)
        self.estadisticas_view = EstadisticasView(self)

        self._repo_usuario = Base_Model(Usuario)
        self._services_usuario = Base_services(self._repo_usuario)
        self.servicios = {"usuario": self._services_usuario}

        self.event_bus = event_bus
        self.event_bus.suscribir("navegacion", self.manejar_accion)

        self.form_usuario = FormularioBase(page, campos_config=usuario)
        self._containers_accion = []

        self._datatables = DataTableManager(main=self.main, dlg=self.show_dlg, page=self.page, listar=self.listar_usuarios)
        self.tabla_usuarios = self._datatables.render_with_pagination(
            head_table="usuario",
            table_items=["id", "nombre", "rol", "fecha_creacion", "fecha_modificacion"],
            page_size=20,
            services=self.servicios
        )

    def registrar_home_view(self, home_view):
        self._home_view = home_view 

    def registrar_container(self, container: ContainerAccion):
        if container not in self._containers_accion:
            self._containers_accion.append(container)

    def _limpiar_containers(self):
        self._containers_accion.clear()

    def manejar_accion(self, accion):
        print(f"🔄 [DISPATCHER] Ejecutando acción: '{accion}'")
        try:
            if self.accion_actual and self.accion_actual != accion:
                self._accion_anterior = self.accion_actual

            self.accion_actual = accion
            self._limpiar_containers()
            self.main.controls.clear()

            if accion == "inicio":
                self._vista_actual = self.home_view
                self.home_view.mostrar()
            elif accion == "registros":
                self._vista_actual = self.registros_view
                self.registros_view.mostrar()
            elif accion == "servicios":
                self._vista_actual = self.agendar_cita_view
                self.agendar_cita_view.mostrar()
            elif accion == "agenda":
                self._vista_actual = self.agenda_view
                self.agenda_view.mostrar()
            elif accion == "registro_cliente":
                self._vista_actual = self.registrar_cliente_view
                self.registrar_cliente_view.mostrar()
            elif accion == "registro_barbero":
                self._vista_actual = self.registrar_barbero_view
                self.registrar_barbero_view.mostrar()
            elif accion == "registro_pago":
                self._vista_actual = self.registrar_pago_view
                self.registrar_pago_view.mostrar()
            elif accion == "estadisticas":
                self._vista_actual = self.estadisticas_view
                self.estadisticas_view.mostrar()
            elif accion == "registro_servicio":
                self._vista_actual = self.registrar_servicio_view
                self.registrar_servicio_view.mostrar()
            elif accion == "salir":
                self.cerrar_sesion()

            if hasattr(self, 'nav_ref') and self.nav_ref:
                self.nav_ref.actualizar_seleccion(accion)
            print(f"✅ [DISPATCHER] Vista '{accion}' cargada con éxito.")
        except Exception as ex:
            print(f"❌ [ERROR DISPATCHER EN ACCION '{accion}']:")
            traceback.print_exc()

    def on_resize(self):
        try:
            for c in self._containers_accion:
                c.on_resize()
            if self._vista_actual and hasattr(self._vista_actual, 'on_resize'):
                self._vista_actual.on_resize()
        except Exception as ex:
            print("❌ [ERROR ON_RESIZE DISPATCHER]:")
            traceback.print_exc()

    def volver_atras(self):
        destino = self._accion_anterior or "inicio"
        self.manejar_accion(destino)

    def on_save(self, e, options=None):
        if options == "usuario":
            try:
                self._services_usuario.create(**self.form_usuario.obtener_datos())
                dlg_callback(
                    self, e, self.page,
                    "La operación fue exitosa",
                    texto("Ha sido agregado satisfactoriamente", color=color_exito),
                    win_height=150,
                    icon=ft.Icons.CHECK_CIRCLE,
                    type_func=True
                )
                self._datatables._load_page(
                    "usuario",
                    page=self._datatables.current_page,
                    page_size=self._datatables.page_size
                )
            except Exception as ex:
                print("❌ [ERROR ON_SAVE USUARIO]:")
                traceback.print_exc()
                dlg_callback(
                    self, e, self.page,
                    "Ha ocurrido un error",
                    texto(f"El Error es: {ex}", color=color_error),
                    win_height=150,
                    icon=ft.Icons.ERROR,
                )
        self.form_usuario.clean()

    def listar_usuarios(self, offset=0, limit=20):
        try:
            items = [
                (u.id, u.nombre, getattr(u, 'rol', 'admin'), u.fecha_creacion, u.fecha_modificacion)
                for u in self._services_usuario.get_all(offset, limit)
            ]
            total = self._services_usuario.count()
            return items, total
        except Exception as ex:
            print("❌ [ERROR LISTAR USUARIOS]:")
            traceback.print_exc()
            return [], 0

    def _restaurar_pickers(self):
        try:
            if hasattr(self, 'form_usuario') and self.form_usuario:
                for attr_name in dir(self.form_usuario):
                    if attr_name.startswith("_picker_"):
                        picker = getattr(self.form_usuario, attr_name)
                        if picker not in self.page.overlay:
                            self.page.overlay.append(picker)
            self.page.update()
        except Exception as ex:
            print("❌ [ERROR RESTAURAR PICKERS]:")
            traceback.print_exc()

    def cerrar_sesion(self):
        print("🚪 [SESION] Cerrando sesión...")
        self.page.session.clear()
        self.page.views.clear()
        self.page.go("/")