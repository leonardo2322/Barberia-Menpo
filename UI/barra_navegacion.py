import traceback
from flet import Column, Container, NavigationRail, NavigationRailDestination, NavigationRailLabelType, Icons, RoundedRectangleBorder, Image, ClipBehavior, ImageFit, CrossAxisAlignment
from utils.recursos import get_resource_path
from config.variables import background_secundario, color_acento

LOGO_PATH = get_resource_path("img/logo.jpg")

class Barra_Navegacion:
    def __init__(self, page, destinations, main, dlg, event_bus, *args, **kwargs):
        super().__init__()
        self.bg = background_secundario 
        self.page = page
        self.destinations = destinations if destinations else []
        self.main = main
        self.show_dlg = dlg
        self.event_bus = event_bus
        self._rail = None
        self._ignore_rail_update = False
        
        logo_src = kwargs.get("logo", str(LOGO_PATH))
        self.logo = Image(
            src=logo_src,
            width=80,
            height=80,
            fit=ImageFit.COVER,
        )
        self.logo_container = Container(
            width=100,
            height=100,
            border_radius=100,
            clip_behavior=ClipBehavior.HARD_EDGE,
            content=self.logo,
        )

    def build(self):
        print("🧭 [NAV] Construyendo Barra_Navegacion con altura fija...")
        
        try:
            win_h = self.page.window.height or self.page.height or 800
        except Exception:
            win_h = 800

        self._rail = NavigationRail(
            selected_index=0,
            label_type=NavigationRailLabelType.ALL,
            min_width=80,
            min_extended_width=180,
            group_alignment=0.0,
            bgcolor=self.bg,
            indicator_color=color_acento,
            indicator_shape=RoundedRectangleBorder(radius=8),
            destinations=[
                NavigationRailDestination(
                    icon=item.get("icon", Icons.HELP_OUTLINE),
                    selected_icon=item.get("selected_icon", Icons.HELP),
                    label=item.get("label", ""),
                ) for item in self.destinations
            ],
            height=win_h,  # ✅ Altura fija para eliminar el error "height is unbounded"
            width=150,
            on_change=lambda e: self._emitir_evento(e.control.selected_index),
        )

        return Column(
            horizontal_alignment=CrossAxisAlignment.CENTER,
            controls=[
                Container(height=10),
                self.logo_container,
                Container(height=10),
                self._rail
            ]
        )

    def _emitir_evento(self, index):
        if index < len(self.destinations):
            accion = self.destinations[index].get("accion")
            print(f"🖱️ [NAV CLICK] Índice: {index} -> Acción: '{accion}'")
            if accion:
                self._ignore_rail_update = True
                try:
                    self.event_bus.emitir("navegacion", accion)
                except Exception as ex:
                    print("❌ [ERROR NAV EMITIR EVENTO]:")
                    traceback.print_exc()
                finally:
                    self._ignore_rail_update = False

    def _on_resize(self, e):
        if self._rail:
            try:
                win_h = self.page.window.height or self.page.height or 800
                win_w = self.page.window.width or self.page.width or 1200
                
                self._rail.height = win_h
                if win_w < 850:
                    self._rail.min_width = 60
                    self._rail.label_type = NavigationRailLabelType.NONE
                else:
                    self._rail.min_width = 80
                    self._rail.label_type = NavigationRailLabelType.ALL
                
                if hasattr(self._rail, 'page') and self._rail.page is not None:
                    self._rail.update()
            except Exception as ex:
                print("❌ [ERROR NAV ON_RESIZE]:")
                traceback.print_exc()

    def actualizar_seleccion(self, accion: str):
        if not self._rail or getattr(self, "_ignore_rail_update", False):
            return
        for i, item in enumerate(self.destinations):
            if item.get("accion") == accion:
                if self._rail.selected_index != i:
                    self._rail.selected_index = i
                    try:
                        if hasattr(self._rail, 'page') and self._rail.page is not None:
                            self._rail.update()
                    except Exception as ex:
                        print("❌ [ERROR NAV ACTUALIZAR SELECCION]:")
                        traceback.print_exc()
                return