import flet as ft
import traceback
from utils.recursos import get_resource_path
from UI.ui_sesion import UI_iniciar_sesion
from db.init_db import create_db_and_tables, limpiar_log_si_es_grande
from UI.ui_principal import UI_Principal

def main(page: ft.Page):
    limpiar_log_si_es_grande(max_mb=5)
    create_db_and_tables()
    
    page.title = "Barbería Menpo — Sistema de Gestión Desktop"
    page.window.width = 1380
    page.window.height = 850
    page.window.min_width = 850
    page.window.min_height = 600
    page.theme_mode = ft.ThemeMode.DARK
    page.window.icon = get_resource_path("statics/img/paper.ico")
    
    print("🚀 [INFO] Iniciando Barbería Menpo...")

    def show_dlg(e, data, instancia):
        try:
            if data:
                dlg = instancia.from_data(data)
                page.dlg = dlg
                page.open(dlg.build())
                page.update()
            else:
                page.open(instancia.build())
                page.update()
        except Exception as ex:
            print("❌ [ERROR DIALOGO]:")
            traceback.print_exc()

    def route_change(route):
        print(f"📌 [RUTA] Cambiando a ruta: {page.route}")
        try:
            page.views.clear()
            user_session = page.session.get("user_nombre")
            
            if page.route == "/Inicio":
                if not user_session:
                    print("🔒 [SEGURIDAD] Sin sesión activa. Redirigiendo a /...")
                    page.route = "/"
                    iniciar_sesion = UI_iniciar_sesion(page, show_dlg)
                    page.views.append(ft.View("/", [iniciar_sesion.build()]))
                else:
                    print("🎨 [LOAD] Cargando vista UI_Principal...")
                    ui_p = UI_Principal(page, show_dlg)
                    page.views.append(ft.View("/Inicio", [ui_p]))
            else:
                print("🔑 [LOAD] Cargando pantalla de Login...")
                iniciar_sesion = UI_iniciar_sesion(page, show_dlg)
                page.views.append(ft.View("/", [iniciar_sesion.build()]))

            page.update()
        except Exception as ex:
            print("❌ [ERROR RUTA]:")
            traceback.print_exc()

    page.on_route_change = route_change
    page.go(page.route)

import sys
import asyncio
from utils.Manager_errors import ManejadorErrores

def _global_excepthook(exctype, value, tb):
    error = value if isinstance(value, Exception) else Exception(str(value))
    ManejadorErrores.manejar(error, contexto=f"Excepción Global ({exctype.__name__})")

def _async_exception_handler(loop, context):
    exception = context.get("exception")
    msg = context.get("message", "Excepción asíncrona no recuperada")
    err = exception if isinstance(exception, Exception) else Exception(msg)
    ManejadorErrores.manejar(err, contexto=f"Asyncio Loop Error: {msg}")

sys.excepthook = _global_excepthook

try:
    loop = asyncio.get_event_loop()
    loop.set_exception_handler(_async_exception_handler)
except Exception:
    pass

if __name__ == "__main__":
    ft.app(target=main)