import inspect
import asyncio
import traceback
from typing import List, Tuple, Optional
from flet import (
    Column, Row, MainAxisAlignment, CrossAxisAlignment,
    DataTable, DataColumn, DataRow, DataCell, Text,
    IconButton, Icons, Colors, Margin, border, BorderSide,
    TextField, ElevatedButton, Switch, FilePicker,
    Container, padding, border_radius, TextButton,
    ScrollMode, FontWeight, alignment
)
from utils.dialogo import dlg_callback

_BG_TABLE      = "#1E1E1E"
_BG_HEADER     = "#2A2200"
_BG_ROW_ALT    = "#1A1A1A"
_COLOR_ACENTO  = "#D4AF37"
_COLOR_TEXTO   = "#F5F5F5"
_COLOR_BORDE   = "#2A2A2A"
_COLOR_EXITO   = "#4CAF50"
_COLOR_ERROR   = "#E53935"

class DataTableManager(Column):
    def __init__(self, main, dlg, page, listar=None, permitir_editar=True, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.main = main
        self.listar = listar
        self.show_dlg = dlg
        self.page = page
        self.permitir_editar = permitir_editar
        self.head_table = None
        self.margin = Margin(left=0, top=10, right=0, bottom=20)
        self._tables = {}
        self.current_page: int = 1
        self.page_size: int = 20
        self.total_rows: Optional[int] = None
        self.pagination_row = None
        self.expand = True
        self.alignment = MainAxisAlignment.CENTER
        self.horizontal_alignment = CrossAxisAlignment.STRETCH
        self.spacing = 10

    def create_data_table(self, head_table: str, table_items: list, data=[], services: dict = {}):
        self.head_table = head_table
        self.servicio = services.get(head_table, None)

        table = DataTable(
            expand=True,
            border=border.all(0, _COLOR_BORDE),
            heading_row_color=_BG_HEADER,
            data_row_color={
                "": _BG_TABLE,
                "hovered": "#252525",
            },
            heading_row_height=48,
            data_row_min_height=48,
            data_row_max_height=56,
            divider_thickness=0,
            vertical_lines=BorderSide(0, "transparent"),
            horizontal_lines=BorderSide(0.5, _COLOR_BORDE),
            columns=[
                DataColumn(
                    label=Container(
                        alignment=alignment.center,
                        content=Text(
                            "Fecha" if item == "fecha" else item.upper(),
                            color=_COLOR_ACENTO,
                            size=11,
                            weight=FontWeight.W_700,
                        )
                    )
                ) for item in table_items
            ] + [
                DataColumn(
                    label=Container(
                        alignment=alignment.center,
                        content=Text(
                            "OPCIONES",
                            color=_COLOR_ACENTO,
                            size=11,
                            weight=FontWeight.W_700,
                        )
                    )
                )
            ]
        )

        table.rows = []
        self._tables[head_table] = (table, table_items)
        return table

    def _load_page(self, head_table: str, page: int = 1, page_size: int = 20):
        print(f"📥 [TABLA LOAD] Cargando página {page} para la tabla '{head_table}'...")
        try:
            self.current_page = page
            self.page_size = page_size
            offset = (page - 1) * page_size

            if inspect.iscoroutinefunction(self.listar):
                result = asyncio.run(self.listar(offset=offset, limit=page_size))
            elif self.listar is not None:
                result = self.listar(offset=offset, limit=page_size)
            else:
                result = []

            if isinstance(result, tuple) and len(result) == 2:
                items, total = result
                self.total_rows = total
            else:
                items = result or []
                self.total_rows = len(items)

            if len(items) > page_size:
                page_items = items[offset: offset + page_size]
            else:
                page_items = items

            tabla = self._tables.get(head_table)
            if tabla is None:
                print(f"⚠️ [TABLA WARN] La tabla '{head_table}' no está registrada en _tables.")
                return
            tabla[0].rows = self.refresh_data(page_items)
            self._render_pagination_controls()

            try:
                tabla[0].update()
            except Exception:
                pass
            try:
                self.update()
            except Exception:
                pass
            try:
                self.main.update()
            except Exception:
                pass
            print(f"✅ [TABLA LOAD OK] Tabla '{head_table}' cargada ({len(page_items)} filas de {self.total_rows} totales).")
        except Exception as ex:
            print(f"❌ [ERROR LOAD PAGE EN TABLA '{head_table}']:")
            traceback.print_exc()

    def _render_pagination_controls(self):
        if self.total_rows is None:
            num_pag = 1
        else:
            num_pag = (self.total_rows + self.page_size - 1) // self.page_size if self.page_size > 0 else 1

        disabled_prev = (self.current_page <= 1)
        disabled_next = (self.current_page >= num_pag)

        btn_prev = ElevatedButton(
            "← Anterior",
            disabled=disabled_prev,
            style=_estilo_btn_paginacion(disabled_prev),
            on_click=lambda e, p=max(1, self.current_page - 1): self._load_page(
                self.head_table, page=p, page_size=self.page_size
            ),
        )
        btn_next = ElevatedButton(
            "Siguiente →",
            disabled=disabled_next,
            style=_estilo_btn_paginacion(disabled_next),
            on_click=lambda e, p=min(num_pag, self.current_page + 1): self._load_page(
                self.head_table, page=p, page_size=self.page_size
            ),
        )

        pagina_text = Text(
            f"Página {self.current_page} de {num_pag}",
            size=12,
            color=_COLOR_ACENTO,
            weight=FontWeight.W_500,
        )

        new_row = Container(
            padding=padding.symmetric(vertical=12),
            alignment=alignment.center,
            content=Row(
                controls=[btn_prev, pagina_text, btn_next],
                alignment=MainAxisAlignment.CENTER,
                vertical_alignment=CrossAxisAlignment.CENTER,
                spacing=16,
            )
        )

        if self.pagination_row:
            try:
                idx = self.controls.index(self.pagination_row)
                self.controls[idx] = new_row
            except ValueError:
                self.controls.append(new_row)
        else:
            self.controls.append(new_row)
        self.pagination_row = new_row

    def refresh_data(self, new_data: List[Tuple]):
        rows = []
        for i, row in enumerate(new_data):
            bg = _BG_ROW_ALT if i % 2 == 0 else _BG_TABLE
            cells = [
                DataCell(
                    Container(
                        alignment=alignment.center,
                        content=Text(
                            f"{cell:.4f}" if isinstance(cell, float) and i in [5, 8]
                            else str(cell) if cell is not None else "",
                            size=12,
                            color=_COLOR_TEXTO,
                        )
                    )
                ) for i, cell in enumerate(row)
            ]

            cells.append(
                DataCell(
                    Container(
                        alignment=alignment.center,
                        content=Row(
                            alignment=MainAxisAlignment.CENTER,
                            controls=[
                                Container(
                                    width=32,
                                    height=32,
                                    border_radius=8,
                                    bgcolor="#2A2A00",
                                    border=border.all(1, _COLOR_ACENTO),
                                    content=IconButton(
                                        icon=Icons.EDIT_OUTLINED,
                                        icon_color=_COLOR_ACENTO,
                                        icon_size=16,
                                        data={"row": row, "row_id": row[0]},
                                        on_click=lambda e: self.edit_row(e),
                                        padding=padding.all(0),
                                    ),
                                ) if self.permitir_editar else Container(),
                                Container(
                                    width=32,
                                    height=32,
                                    border_radius=8,
                                    bgcolor="#2A0000",
                                    border=border.all(1, _COLOR_ERROR),
                                    content=IconButton(
                                        icon=Icons.DELETE_OUTLINE,
                                        icon_color=_COLOR_ERROR,
                                        icon_size=16,
                                        data={
                                            "row": row,
                                            "row_id": row[0],
                                            "nombre": row[2] if self.head_table == "Pacientes" else row[1] if len(row) > 1 else ""
                                        },
                                        on_click=lambda e: self.permiso_eliminar(e),
                                        padding=padding.all(0),
                                    ),
                                ),
                            ],
                            spacing=8,
                        )
                    )
                )
            )
            rows.append(DataRow(cells=cells, color=bg))
        return rows

    def render_with_pagination(self, head_table: str, table_items: list, page_size: int = 20, total_rows: Optional[int] = None, services: dict = {}):
        if head_table not in self._tables:
            table = self.create_data_table(head_table, table_items, services=services)
            tabla_container = Container(
                expand=True,
                bgcolor=_BG_TABLE,
                border_radius=16,
                border=border.all(1, _COLOR_BORDE),
                padding=padding.all(10),
                alignment=alignment.center,
                content=Row(
                    controls=[table],
                    alignment=MainAxisAlignment.CENTER,
                    scroll=ScrollMode.AUTO,
                    expand=True
                )
            )
            self.controls.append(tabla_container)
        else:
            table = self._tables[head_table][0]

        self.page_size = page_size
        self._load_page(head_table, page=1, page_size=page_size)
        return self

    def edit_row(self, e):
        try:
            data = e.control.data
            row_id = data.get("row_id")
            if self.head_table == "citas":
                from utils.dialogo_editar_cita import abrir_dialogo_editar_cita
                return abrir_dialogo_editar_cita(
                    self.main, e, self.page, int(row_id),
                    reload_callback=lambda: self._load_page(self.head_table, page=self.current_page)
                )

            instancia = self.servicio.get_by_id(int(row_id))
            if instancia:
                if hasattr(instancia, 'dict'):
                    campos = instancia.dict()
                elif hasattr(instancia, '__dict__'):
                    campos = instancia.__dict__
                else:
                    campos = instancia

                controles = []
                for k, v in campos.items():
                    if k in ("id", "fecha_creacion", "fecha_modificacion"):
                        continue
                    tf = TextField(label=k.capitalize(), value=str(v) if v is not None else "")
                    controles.append(tf)

                def guardar_cambios(e):
                    nuevos = {}
                    for ctrl in controles:
                        nuevos[ctrl.label.lower()] = ctrl.value
                    try:
                        self.servicio.update(instancia, nuevos)
                        self._load_page(self.head_table, page=self.current_page, page_size=self.page_size)
                    except Exception as ex:
                        print("❌ [ERROR GUARDAR CAMBIOS EDIT ROW]:")
                        traceback.print_exc()

                dlg_callback(
                    self, e=e, page=self.page,
                    content=Column(controls=controles, spacing=10),
                    title=f"Editar {self.head_table}",
                    icon=Icons.EDIT,
                    color_icon=_COLOR_ACENTO,
                    action_def=guardar_cambios,
                    win_height=350
                )
        except Exception as ex:
            print("❌ [ERROR EDIT ROW]:")
            traceback.print_exc()

    def permiso_eliminar(self, e):
        data = e.control.data
        row_id = data.get("row_id")
        nombre = data.get("nombre")
        dlg_callback(
            self, e=e, page=self.page,
            content=Text(f"Esta acción no se puede deshacer.", color=Colors.AMBER),
            title=f"¿Eliminar a {nombre}?",
            icon=Icons.WARNING_AMBER_OUTLINED,
            color_icon=_COLOR_ERROR,
            action_def=lambda e: self.delete_row(e, row_id, nombre),
            win_height=150,
            icon_btn=Icons.DELETE_OUTLINE
        )

    def delete_row(self, e, row_id, nombre):
        try:
            resultado = self.servicio.delete(id=row_id)
            if 'success' in resultado:
                self._load_page(head_table=self.head_table, page=self.current_page, page_size=self.page_size)
                return dlg_callback(
                    self, e=e, page=self.page,
                    content=Text(f"{nombre} eliminado correctamente.", color=_COLOR_EXITO),
                    title="Eliminado",
                    icon=Icons.CHECK_CIRCLE_OUTLINE,
                    color_icon=_COLOR_EXITO,
                    win_height=140,
                    icon_btn=Icons.CHECK
                )
        except Exception as ex:
            print("❌ [ERROR DELETE ROW]:")
            traceback.print_exc()
            return dlg_callback(
                self, e=e, page=self.page,
                content=Text(f"{ex}", color=Colors.RED),
                title="Error al eliminar",
                icon=Icons.ERROR_OUTLINE,
                color_icon=_COLOR_ERROR,
                win_height=140,
                icon_btn=Icons.WARNING_OUTLINED
            )

def _estilo_btn_paginacion(disabled: bool):
    from flet import ButtonStyle, RoundedRectangleBorder
    return ButtonStyle(
        bgcolor=_COLOR_ACENTO if not disabled else "#2A2A2A",
        color="#111111" if not disabled else "#666666",
        shape=RoundedRectangleBorder(radius=8),
        padding=padding.symmetric(horizontal=16, vertical=10),
        elevation=2 if not disabled else 0,
    )