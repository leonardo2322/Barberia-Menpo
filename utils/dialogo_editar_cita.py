import flet as ft
from datetime import datetime
from config.variables import color_acento, color_borde, color_texto, color_exito, color_error, background_card
from config.tipografia import texto
from config.botones_app import boton
from utils.dialogo import dlg_callback

def abrir_dialogo_editar_cita(mediador, e, page, cita_id: int, reload_callback=None):
    """
    Abre un diálogo dedicado para editar cliente, barbero, servicio, fecha/hora y notas de una cita existente.
    El estado de la cita NO se modifica desde este diálogo.
    """
    try:
        cita = mediador._cita_service.get_by_id(cita_id)
        if not cita:
            raise ValueError("Cita no encontrada")

        clientes = mediador._cliente_service.get_all(offset=0, limit=200)
        barberos = mediador._barbero_service.get_all(offset=0, limit=200)
        servicios = mediador._servicio_service.get_all(offset=0, limit=200)

        dd_cliente = ft.Dropdown(
            label="Cliente",
            value=str(cita.cliente_id),
            options=[ft.dropdown.Option(key=str(c.id), text=c.nombre) for c in clientes]
        )
        dd_barbero = ft.Dropdown(
            label="Barbero",
            value=str(cita.barbero_id),
            options=[ft.dropdown.Option(key=str(b.id), text=b.nombre) for b in barberos]
        )
        dd_servicio = ft.Dropdown(
            label="Servicio",
            value=str(cita.servicio_id),
            options=[ft.dropdown.Option(key=str(s.id), text=s.nombre_servicio) for s in servicios]
        )
        tf_notas = ft.TextField(
            label="Notas (opcional)",
            value=cita.notas or "",
            multiline=True,
            min_lines=2,
            max_lines=3
        )

        fecha_sel = [cita.fecha_hora.date()]
        hora_sel = [cita.fecha_hora.time()]

        txt_fecha = ft.Text(fecha_sel[0].strftime("%d/%m/%Y"), color=color_acento, size=13, weight="bold")
        txt_hora = ft.Text(hora_sel[0].strftime("%I:%M %p"), color=color_acento, size=13, weight="bold")

        date_picker = ft.DatePicker(value=cita.fecha_hora)
        time_picker = ft.TimePicker(value=cita.fecha_hora.time())

        def on_fecha_change(e_dp):
            if date_picker.value:
                fecha_sel[0] = date_picker.value.date()
                txt_fecha.value = fecha_sel[0].strftime("%d/%m/%Y")
                page.update()

        def on_hora_change(e_tp):
            if time_picker.value:
                hora_sel[0] = time_picker.value
                txt_hora.value = hora_sel[0].strftime("%I:%M %p")
                page.update()

        date_picker.on_change = on_fecha_change
        time_picker.on_change = on_hora_change

        page.overlay[:] = [
            c for c in page.overlay
            if not isinstance(c, (ft.DatePicker, ft.TimePicker))
        ]
        page.overlay.extend([date_picker, time_picker])
        page.update()

        seccion_fecha_hora = ft.Container(
            bgcolor=background_card,
            border_radius=12,
            border=ft.border.all(1, color_borde),
            padding=12,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Text("Fecha y Hora de la Cita", color=color_texto, size=13, weight="bold"),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Icon(ft.Icons.CALENDAR_TODAY, color=color_acento, size=18),
                                    txt_fecha,
                                ]
                            ),
                            boton("Cambiar Fecha", icon=ft.Icons.EDIT_CALENDAR, w=150,
                                  onclick=lambda e_btn: page.open(date_picker)),
                        ]
                    ),
                    ft.Divider(height=1, color=color_borde),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Icon(ft.Icons.ACCESS_TIME, color=color_acento, size=18),
                                    txt_hora,
                                ]
                            ),
                            boton("Cambiar Hora", icon=ft.Icons.SCHEDULE, w=150,
                                  onclick=lambda e_btn: page.open(time_picker)),
                        ]
                    ),
                ]
            )
        )

        def guardar_cambios(e_save):
            try:
                if not dd_cliente.value or not dd_barbero.value or not dd_servicio.value:
                    raise ValueError("Cliente, barbero y servicio son obligatorios.")

                nueva_dt = datetime.combine(fecha_sel[0], hora_sel[0])

                mediador._cita_service.update(
                    id=cita_id,
                    cliente_id=int(dd_cliente.value),
                    barbero_id=int(dd_barbero.value),
                    servicio_id=int(dd_servicio.value),
                    fecha_hora=nueva_dt,
                    notas=tf_notas.value.strip() if tf_notas.value else None
                )

                if reload_callback:
                    reload_callback()

                dlg_callback(
                    mediador, e_save, page,
                    "Cita Actualizada",
                    texto("Los datos de la cita han sido actualizados correctamente.", color=color_exito),
                    win_height=120,
                    icon=ft.Icons.CHECK_CIRCLE
                )
            except Exception as ex:
                dlg_callback(
                    mediador, e_save, page,
                    "Error al actualizar",
                    texto(str(ex), color=color_error),
                    win_height=120,
                    icon=ft.Icons.ERROR
                )

        form_col = ft.Column(
            controls=[
                dd_cliente,
                dd_barbero,
                dd_servicio,
                seccion_fecha_hora,
                tf_notas
            ],
            spacing=10
        )

        dlg_callback(
            mediador, e, page,
            f"Editar Cita #{cita_id}",
            form_col,
            win_height=560,
            icon=ft.Icons.EDIT_OUTLINED,
            color_icon=color_acento,
            action_def=guardar_cambios
        )

    except Exception as ex:
        print(f"❌ Error en abrir_dialogo_editar_cita: {ex}")
