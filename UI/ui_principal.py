from flet import Column, Row, MainAxisAlignment, CrossAxisAlignment, Page, ScrollMode, Container
from utils.dialogo import dlg_callback
from utils.recursos import get_resource_path
from config.botones_nav import botones_navegacion
from config.variables import background_app
from UI.barra_navegacion import Barra_Navegacion as Nav_Bar
from UI.card_structura import Cards_Estructura
from utils.Event_bus import EventBus
from App.dispatcher import MediadorPrincipal
from config.barra_acciones import ContainerAccion

RUTA_IMAGEN_LOGO = get_resource_path("img/logo.jpg")

class UI_Principal(Column):
    def __init__(self, page: Page, dlg, **kwargs):
        super().__init__(**kwargs)
        self.page = page
        self.show_dlg = dlg
        self.func_dlg = dlg_callback
        self.event_bus = EventBus()
        self.scroll = ScrollMode.AUTO
        self.expand = True 
        self._containers_accion = []
        
        self.page.window.on_event = self._on_window_event
        self.main = Column(
            scroll=ScrollMode.AUTO,
            expand=True,
            alignment=MainAxisAlignment.START,
            horizontal_alignment=CrossAxisAlignment.CENTER,
        )
        
        self.page.on_resize = self._on_resize
        self.mediador = MediadorPrincipal(self.main, self.page, self.event_bus, dlg=self.show_dlg)
        self.nav = Nav_Bar(
            destinations=botones_navegacion,
            bg=background_app,
            page=self.page,
            main=self.main,
            dlg=self.show_dlg,
            event_bus=self.event_bus,
            logo=str(RUTA_IMAGEN_LOGO)
        )
        self.mediador.nav_ref = self.nav

        # Cargar vista inicial
        self.mediador.manejar_accion("inicio")
        
        self.controls.append(
            Row(
                controls=[
                    Cards_Estructura(self.nav.build())._build_ui(),
                    Row(
                        controls=[self.main],
                        expand=True,
                    )
                ],
                expand=True,
                vertical_alignment=CrossAxisAlignment.START,
                spacing=0,
            )
        )

    def registrar_container(self, container: ContainerAccion):
        self._containers_accion.append(container)

    def _on_resize(self, e):
        try:
            for c in self.mediador._containers_accion:
                if hasattr(c, 'on_resize'):
                    c.on_resize()
            self.mediador.on_resize()
            if hasattr(self.nav, '_on_resize'):
                self.nav._on_resize(e)
            self.update()
        except Exception as ex:
            print(f"❌ [ERROR UI_PRINCIPAL ON_RESIZE]: {ex}")

    def _on_window_event(self, e):
        if e and getattr(e, 'data', '') in ("maximize", "restore", "unmaximize", "resized"):
            import time
            time.sleep(0.05)
            self._on_resize(e)