from flet import Text, Icons, Colors, Container, Row, MainAxisAlignment,CrossAxisAlignment
from utils.dialogo import dlg_callback
from config.barra_acciones import ContainerAccion
from config.botones_app import boton

#esta es para la edicion de registros, se puede usar para agregar usuarios y archivos en la app web pero para este caso no sirve


class RegistrosView:
    def __init__(self,mediador,*args,**kwargs):
        self.m = mediador

    def mostrar_registros(self):
            self.m.main.controls.clear()
            self.m._limpiar_containers()
            # ✅ restaurar el picker de form_picker en el overlay
            self.m._restaurar_pickers()
            

            # ✅ usar ContainerAccion
            cont = ContainerAccion(
                h=100,
                botones=[
                    boton(
                        "agg usuario",
                        icon=Icons.SUPERVISED_USER_CIRCLE,
                        onclick=lambda e: dlg_callback(
                            self.m, e, self.m.page,
                            "Agregar Usuario",
                            self.m.form_usuario.build(),
                            win_height=250,
                            icon=Icons.SUPERVISED_USER_CIRCLE,
                            color_icon=Colors.CYAN,
                            action_def=lambda e: self.m.on_save(e, options="usuario")
                        )
                    ),
                    boton(
                        "Agregar Archivo",
                        w=170,
                        icon=Icons.INSERT_DRIVE_FILE,
                        onclick=lambda e: dlg_callback(
                            self.m, e, self.m.page,
                            "Selecciona un archivo para trabajar con el",
                            self.m.form_picker.build(),
                            win_height=300,
                            icon=Icons.UPLOAD_FILE,
                            color_icon=Colors.CYAN,
                            action_def=lambda e: print("Archivo seleccionado:", self.m.form_picker.selected_file)
                        )
                    ),
                    boton(
                        "Editar el archivo",
                        icon=Icons.EDIT,
                        disabled=not self.m.activo_btn,
                        w=170,
                        onclick=lambda e: self.m.Edicion_de_archivo(e)
                    ),
                    self.m.texto_informativo
                ],
                page=self.m.page
            )
            self.m.registrar_container(cont)  # ✅ registrar para resize

            self.m.main.controls.extend([
                cont.build(),
                Container(height=30),
                Row(
                    controls=[self.m.tabla_usuarios],
                    alignment=MainAxisAlignment.CENTER,
                    vertical_alignment=CrossAxisAlignment.START
                ),
                Container(height=30),
            ])
            self.m.form_picker.clean()
            self.m.main.update()
