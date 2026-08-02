class VistaBase:
    def __init__(self, mediador):
        self.m = mediador
        self._containers_resize = []

    def _get_ancho(self):
        """Calcula el ancho fluido disponible restando el menú de navegación lateral"""
        try:
            ancho_viewport = self.m.page.width
            if not ancho_viewport or ancho_viewport <= 0:
                ancho_viewport = self.m.page.window.width or 1200
        except Exception:
            ancho_viewport = 1200

        # Ancho mínimo garantizado para evitar colapsos visuales en ventanas muy pequeñas
        ancho_disponible = max(ancho_viewport - 140, 600)
        return ancho_disponible

    def registrar_para_resize(self, container, es_columna=False, descuento=0):
        self._containers_resize.append({
            "container": container,
            "es_columna": es_columna,
            "descuento": descuento
        })

    def on_resize(self):
        """Actualiza dinámicamente los componentes al cambiar el tamaño de la ventana"""
        ancho = self._get_ancho()
        for item in self._containers_resize:
            c = item["container"]
            if c and c.page:
                try:
                    c.width = max(ancho - item["descuento"], 300)
                    c.update()
                except Exception:
                    pass

    def mostrar(self):
        raise NotImplementedError