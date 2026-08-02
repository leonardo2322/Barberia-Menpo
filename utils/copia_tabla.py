from flet import Column, Row, MainAxisAlignment, CrossAxisAlignment, DataTable, DataColumn, DataRow, DataCell, Text, IconButton, Icons, Colors, Margin, border,BorderSide, TextField, ElevatedButton,Switch, FilePicker
# from config.tipografia import texto
from utils.dialogo import dlg_callback
from typing import List, Tuple, Optional, Callable, Any
import inspect
import asyncio

class DataTableManager(Column):
    def __init__(self, main,dlg,page,listar= None,permitir_editar =True,*args, **kwargs): 
        super().__init__(*args, **kwargs)
        self.main = main
        self.listar = listar
        self.show_dlg = dlg
        self.page = page
        self.head_table = None
        self.margin = Margin(left=10, top=10, right=10, bottom=20)
        self._tables = {}
         # ---- estado para paginación ----
        self.permitir_editar = permitir_editar
        self.current_page: int = 1
        self.page_size: int = 20
        self.total_rows: Optional[int] = None   # si lo conoces, ponlo; si no, se calcula
        self.pagination_row = None         

        self.alignment = MainAxisAlignment.CENTER,
        self.horizontal_alignment = CrossAxisAlignment.CENTER
        self.spacing = 10
    
    def create_data_table(self, head_table:str, table_items:list, data=[], services:dict = {}):
        """
        Genera una tabla con los datos proporcionados.
        
        Parámetros:
            head_table (str): Nombre de la tabla.
            table_items (list): Lista de encabezados.
            data (list, opcional): Lista de tuplas con los datos.

        Retorna:
            ft.DataTable: Una instancia de DataTable con los datos cargados.
        """
        self.head_table = head_table
        self.servicio = services.get(head_table, None)
        # Mapeo de clases según el tipo de tabla debe estar definida de esta manera y pasada por parametro
        print("Servicios disponibles:", services)   
        if self.servicio is None:
            print(f"Tabla '{head_table}' sin servicio asignado aún.")
            
        
        table = DataTable(
            expand=True,
            border=border.all(0, "#D1D5DB"),
            heading_row_color=Colors.BLUE_100,
            data_row_color=Colors.WHITE10,
            heading_row_height=45,
            divider_thickness=0.5,
            vertical_lines=BorderSide(0.7, "black"),
            horizontal_lines=BorderSide(0.7, "black"),
            columns=[
                DataColumn(
                    label=Text(
                        "Fecha " if item == "fecha" else item,
                        color=Colors.BLACK
                    )
                ) for item in table_items
            ] + [
                DataColumn(label=Text("Opciones", color=Colors.BLACK))
            ]
        )

        table.rows = []
        self._tables[head_table] = (table, table_items)
        return table
    
    async def _call_listar(self, offset: int, limit: int):
        """
        Llama a self.listar. Intenta pasar offset/limit si la función lo acepta.
        Si listar devuelve (items, total) se lo usa. Si devuelve solo items, se intenta calcular total.
        """
        if self.listar is None:
            return [], 0

        # detectamos si listar acepta offset/limit
        try:
            sig = inspect.signature(self.listar)
            params = sig.parameters
            accepts_offset = 'offset' in params or 'start' in params
            accepts_limit = 'limit' in params or 'page_size' in params or 'limit' in params
        except Exception:
            accepts_offset = accepts_limit = False

        # Si listar es async
        if inspect.iscoroutinefunction(self.listar):
            if accepts_offset and accepts_limit:
                result = await self.listar(offset=offset, limit=limit)
            elif accepts_offset and not accepts_limit:
                result = await self.listar(offset=offset)
            else:
                # no acepta offset/limit -> devuelve todo
                result = await self.listar()
        else:
            # sync
            if accepts_offset and accepts_limit:
                result = self.listar(offset=offset, limit=limit)
            elif accepts_offset and not accepts_limit:
                result = self.listar(offset=offset)
            else:
                result = self.listar()

        # result puede ser: (items, total) o solo items
        if isinstance(result, tuple) and len(result) >= 2:
            items, total = result[0], int(result[1])
        else:
            items = result or []
            total = None  # desconocido; el que llama puede calcular len(items) o necesitar una query extra

        return items, total
    

    def _load_page(self, head_table: str, page: int = 1, page_size: int = 20):
        self.current_page = page
        self.page_size = page_size
        offset = (page - 1) * page_size

        if inspect.iscoroutinefunction(self.listar):
            result = asyncio.run(self.listar(offset=offset, limit=page_size))
        elif self.listar is not None:
            result = self.listar(offset=offset, limit=page_size)  # ✅ llamar, no retornar
        else:
            result = []

        # ✅ desempacar (items, total) o solo items
        if isinstance(result, tuple) and len(result) == 2:
            items, total = result
            self.total_rows = total
        else:
            items = result or []
            self.total_rows = len(items)

        # slice local si listar no pagina por sí sola
        if len(items) > page_size:
            page_items = items[offset: offset + page_size]
        else:
            page_items = items

        # actualizar tabla
        tabla = self._tables.get(head_table)
        if tabla is None:
            return
        tabla[0].rows = self.refresh_data(page_items)

        self._render_pagination_controls()

        try:
            self.main.update()
        except Exception:
            pass
    
    def _render_pagination_controls(self):
        """
        Crea o actualiza el Row que contiene los botones 'Anterior' y 'Siguiente' y el texto de página.
        """
        if self.total_rows is None:
            num_pag = 1
        else:
            num_pag = (self.total_rows + self.page_size - 1) // self.page_size if self.page_size > 0 else 1

        # crear botones con captura correcta de página destino
        disabled_prev = (self.current_page <= 1)
        disabled_next = (self.current_page >= num_pag)

        btn_prev = ElevatedButton(
            "Anterior",
            on_click=lambda e, p=max(1, self.current_page - 1): self._load_page(self.head_table, page=p, page_size=self.page_size),
            disabled=disabled_prev
        )
        btn_next = ElevatedButton(
            "Siguiente",
            on_click=lambda e, p=min(num_pag, self.current_page + 1): self._load_page(self.head_table, page=p, page_size=self.page_size),
            disabled=disabled_next
        )

        pagina_text = Text(f"Página {self.current_page} de {num_pag}", size=12, color=Colors.WHITE)

        new_row = Row(
            controls=[btn_prev, pagina_text, btn_next],
            alignment=MainAxisAlignment.CENTER,
            vertical_alignment=CrossAxisAlignment.CENTER
        )

        # reemplazamos la fila de paginación si ya existe
        if self.pagination_row:
            try:
                idx = self.controls.index(self.pagination_row)
                if new_row is not None:
                    self.controls[idx] = new_row
            except ValueError:
                if new_row is not None:
                    self.controls.append(new_row)
        else:
            if new_row is not None:
                self.controls.append(new_row)
        self.pagination_row = new_row

    
    
   
    def refresh_data(self, new_data: List[Tuple]):
        """
        Convierte `new_data` (lista de tuplas) en DataRow list. Misma lógica que tenías.
        """
        return [
            DataRow(
                cells=[
                    DataCell(
                        Text(f"{cell:.4f}" if isinstance(cell, float) and i in [5, 8] else cell,
                             size=12, color=Colors.WHITE)
                    ) for i, cell in enumerate(row)
                ] + [
                    DataCell(Row(controls=[
                        IconButton(icon="create", icon_color="blue", data={"row": row, "row_id": row[0], "nombre": row[2]},
                                   on_click=lambda e, r=row: self.edit_row(e)) if self.permitir_editar else IconButton(),
                        IconButton(icon=Icons.DELETE, icon_color="red",
                                   data={"row": row, "row_id": row[0],
                                         "nombre": row[2] if self.head_table == "Pacientes" else row[1]},
                                   on_click=lambda e: self.permiso_eliminar(e)),
                    ], spacing=12))
                ]
            ) for row in new_data
        ]
    
    # ------------------- API pública para usar la paginación -------------------
    def render_with_pagination(self, head_table: str, table_items: list, page_size: int = 20, total_rows: Optional[int] = None, services: dict = {}):
        """
        Construye la tabla y dispara la carga de la primera página.
        - head_table: nombre de la tabla
        - table_items: encabezados
        - page_size: tamaño de página
        - total_rows: total conocido (opcional)
        - services: dic de servicios (igual que antes)
        """
        if head_table not in self._tables:
            table = self.create_data_table(head_table, table_items, services=services)
            self.controls.append(table)  # agregar a la UI
        else:
            ("Tabla ya existe, no se crea de nuevo.")
            table = self._tables[head_table][0]

        self.page_size = page_size
        self._load_page(head_table, page=1, page_size=page_size)
        return self

    def edit_row(self,e):
        """Método para editar una fila"""
        data = e.control.data
        row = data.get("row")
        row_id = data.get("row_id")
        instancia = self.servicio.get_by_id(int(row_id))
        if instancia:
        # ✅ compatibe con SQLModel y con dict nativo
            if hasattr(instancia, 'dict'):
                campos = instancia.dict()  # SQLModel/Pydantic
            elif hasattr(instancia, '__dict__'):
                campos = instancia.__dict__  # objeto normal
            else:
                campos = instancia

            # ✅ campo imagen como TextField readonly
            campo_imagen_ref = None

            controles = []
            orden = ["id", "titulo", "imagen", "precio", "quantity", "detalles", "disponible"]

            # ✅ ordenar campos según el orden definido, los que no estén van al final
            campos_ordenados = sorted(
                campos.items(),
                key=lambda x: orden.index(x[0]) if x[0] in orden else len(orden)
            )
            for k, v in campos_ordenados:
                if k in ["fecha_creacion", "fecha_modificacion"]:
                    continue

                # ✅ detectar booleano y usar Switch
                if isinstance(v, bool)or k == "disponible":
                    controles.append(
                        Switch(label=k, value=v, data=k)
                    )
                elif k == "imagen":
                # ✅ TextField readonly para mostrar la ruta
                    tf_imagen = TextField(
                        label="imagen",
                        value=str(v),
                        read_only=True,  # ✅ solo se llena con el picker
                        data=k,
                        disabled=bool(v),  # ✅ no editable manualmente
                    )
                    campo_imagen_ref = tf_imagen  # ✅ guardar referencia
                    controles.append(tf_imagen)
                elif k == "detalles":
                    controles.append(
                        TextField(
                            label=k,
                            value=str(v),
                            data=k,
                            multiline=True,
                            min_lines=3,
                            max_lines=6,
                            max_length=300,
                            hint_text="Descripción del producto"
                        )
                    )
                else:
                    controles.append(
                        TextField(
                            label=k,
                            value=str(v) if k != "contraseña" else "",
                            disabled=True if k == "id" else False,
                            data=k,
                            password=True if k == "contraseña" else False,
                            hint_text=k if k != "contraseña" else "Dejar en blanco para no cambiar"
                        )
                    )
            picker = FilePicker()
            self.page.overlay[:] = [
                c for c in self.page.overlay
                if not isinstance(c, FilePicker)
            ]
            self.page.overlay.append(picker)

            def on_result(e):
                if e.files and campo_imagen_ref:
                    ruta_original = e.files[0].path
                    try:
                        # ✅ copiar imagen y obtener ruta relativa
                        ruta_relativa = self.servicio.generador.copiar_imagen(ruta_original)
                        campo_imagen_ref.value = ruta_relativa
                        self.page.update()
                    except Exception as ex:
                        print(f"Error al copiar imagen: {ex}")
                        # si el servicio no tiene generador simplemente guarda la ruta original
                        campo_imagen_ref.value = ruta_original
                        self.page.update()
            picker.on_result = on_result
            self.page.update()

        # ✅ botón para abrir el picker — va dentro del Column del diálogo
            btn_imagen = ElevatedButton(
                "Seleccionar imagen",
                icon=Icons.IMAGE,
                on_click=lambda e: picker.pick_files(
                    allowed_extensions=["jpg", "png", "webp", "jpeg"]
                )
            )
            if campo_imagen_ref:
                controles.append(btn_imagen)

            datos = Column(controls=controles)

            es_json = isinstance(instancia, dict)
            accion = (
                lambda e: self.on_guardar_json(e, instancia, datos)      # ✅ sync para JSON
                if es_json else
                lambda e: self.on_guardar_resultado(e, instancia, datos)  # ✅ async para BD
            )

            dlg_callback(self,e=e,
                        page=self.page,
                        content=datos,title=f"Editar Elemento {row[1]}",
                        icon=Icons.CREATE,color_icon="blue",
                        action_def=accion,
                        win_height=500,
                        type_func=not es_json) 

    async def on_guardar_resultado(self,e,instancia,datos):
        async def wrapper(e):
            nuevos_valores = {
                    control.data: control.value
                    for control in datos.controls
                    if len(control.value) > 0 
                    or control.data == "opcional"
                    }
            try:
                resultado = await self.servicio.update(instancia,nuevos_valores)
                if resultado:
                    self._load_page(
                        head_table=self.head_table,
                        page=self.current_page,
                        page_size=self.page_size
                    )
                    
                    return dlg_callback(self,e=e,page=self.page,content=Text("El usuario ha sido modificado exitosamente",color=Colors.GREEN),title=f"Modificaste el campo",icon=Icons.CHECK,color_icon=Colors.GREEN,win_height=140,icon_btn=Icons.CHECK)
            except ValueError as ve:
                dlg_callback(
                    self,
                    e,
                    self.page,
                    "No se han hecho cambios ",
                    Text(f"El Error es: {ve}",color=Colors.RED),
                    win_height=150,
                    icon=Icons.ERROR,
                    )
            except Exception as ex:
                dlg_callback(
                    self,
                    e,
                    self.page,
                    "Ha ocurrido un error ",
                    Text(f"El Error es: {ex}",color=Colors.RED),
                    win_height=150,
                    icon=Icons.ERROR,
                    )
        await wrapper(e)
        self.main.update()

    def on_guardar_json(self, e, instancia: dict, datos, validador=None):
        nuevos_valores = {
            control.data: int(control.value) if isinstance(control.value, str) 
            and control.value.isdigit() else control.value
            for control in datos.controls
            if hasattr(control, "value") and control.value is not None 
            and str(control.value) != ""
        }

        # ✅ validar solo si se pasó un validador
        if validador:
            try:
                validador(**{**instancia, **nuevos_valores})
            except ValueError as ve:
                dlg_callback(
                    self, e=e, page=self.page,
                    content=Text(str(ve), color=Colors.AMBER),
                    title="Datos inválidos",
                    icon=Icons.WARNING,
                    win_height=150
                )
                return

        # ✅ si pasa validación, guardar
        try:
            resultado = self.servicio.update(instancia, nuevos_valores)
            if resultado:
                self._load_page(
                    head_table=self.head_table,
                    page=self.current_page,
                    page_size=self.page_size
                )
                dlg_callback(
                    self, e=e, page=self.page,
                    content=Text("El item ha sido modificado exitosamente", color=Colors.GREEN),
                    title="Modificado correctamente",
                    icon=Icons.CHECK,
                    color_icon=Colors.GREEN,
                    win_height=140,
                    icon_btn=Icons.CHECK
                )
        except Exception as ex:
            dlg_callback(
                self, e=e, page=self.page,
                content=Text(f"Error: {ex}", color=Colors.RED),
                title="Error al modificar",
                icon=Icons.ERROR,
                win_height=150
            )
        self.main.update()
    def permiso_eliminar(self,e):
        data = e.control.data
        row_id = data.get("row_id")
        nombre = data.get("nombre")
        dlg_callback(self,e=e,page=self.page,content=Text("Presiona aceptar para eliminar si estas seguro",color=Colors.AMBER),title=f"Estas seguro de querer Eliminar a {nombre}",icon=Icons.WARNING,color_icon="red",action_def=lambda e:self.delete_row(e,row_id,nombre),win_height=200,icon_btn=Icons.DELETE)
        
    def delete_row(self,e, row_id,nombre):
        """Método para eliminar una fila"""
        try:
            resultado = self.servicio.delete(id=row_id)
            if 'success' in resultado:
                # ✅ recargar la página actual correctamente
                self._load_page(
                    head_table=self.head_table,
                    page=self.current_page,
                    page_size=self.page_size
                )
                return dlg_callback(
                    self, e=e, page=self.page,
                    content=Text("El usuario ha sido eliminado exitosamente", color=Colors.GREEN),
                    title=f"Eliminaste a {nombre}",
                    icon=Icons.CHECK,
                    color_icon=Colors.GREEN,
                    win_height=140,
                    icon_btn=Icons.CHECK
                )
        except Exception as ex:
            return dlg_callback(
                self, e=e, page=self.page,
                content=Text(f"El error es: {ex}", color=Colors.RED),
                title="Error de ejecución",
                icon=Icons.CHECK,
                color_icon="red",
                win_height=140,
                icon_btn=Icons.WARNING
            )

