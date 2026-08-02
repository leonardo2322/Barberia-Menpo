from flet import Column, TextField, MainAxisAlignment, Dropdown, dropdown, FilePicker,ElevatedButton, Icons,RadioGroup, Radio,Switch,CrossAxisAlignment
import bcrypt
class FormularioBase:
    def __init__(self, page, campos_config):
        self.page = page
        self.campos = {}
        self.campos_config = campos_config

        # Construir campos según configuración
        for nombre, cfg in campos_config.items():
            if cfg["tipo"] == "text":
                self.campos[nombre] = TextField(
                    label=cfg.get("label", nombre.capitalize()),
                    hint_text=cfg.get("hint", ""),
                    disabled=cfg.get("disabled", False)
                )
            elif cfg["tipo"] == "switch":
                self.campos[nombre] = Switch(
                    label=cfg.get("label", nombre.capitalize()),
                    value=cfg.get("value", False),  # valor inicial
                )
            elif cfg["tipo"] == "dropdown":
                self.campos[nombre] = Dropdown(
                    label=cfg.get("label", nombre.capitalize()),
                    options=[dropdown.Option(o) for o in cfg.get("options", [])]
                )
            elif cfg["tipo"] == "password":
                self.campos[nombre] = TextField(
                    label=cfg.get("label", nombre.capitalize()),
                    hint_text=cfg.get("hint", ""),
                    password=True,
                )
            elif cfg["tipo"] == "filepicker":
                picker = FilePicker()
                # ✅ guardar como atributo para poder re-agregarlo después
                setattr(self, f"_picker_{nombre}", picker)
                
                self.page.overlay.append(picker)
                self.page.update()

                def on_result(e, n=nombre):
                    if e.files:
                        seleccion = ", ".join(f.path for f in e.files)
                        nombre_archivo = ", ".join(f.name for f in e.files)
                        self.campos[n + "_resultado"].value = seleccion
                        self.campos["file_name"] = nombre_archivo
                        self.page.update()

                picker.on_result = on_result

                boton = ElevatedButton(
                    text=cfg.get("label", "Seleccionar archivo"),
                    icon=Icons.UPLOAD_FILE,
                    on_click=lambda _, p=picker, n=nombre: self._abrir_picker(p, cfg)  # ✅ método separado
                )
                self.campos[nombre + "_resultado"] = TextField(
                    label=cfg.get("label", "No asignaste label"),
                    read_only=True
                )
                self.campos[nombre] = boton

            elif cfg['tipo'] == "radio":
                opciones = cfg.get("options", {})
                if isinstance(opciones, dict):
                    controles = [Radio(value=k, label=v) for k, v in opciones.items()]
                elif isinstance(opciones, list):
                    controles = [Radio(value=o, label=o) for o in opciones]
                else:
                    controles = []

                rg = RadioGroup(content=Column(controls=controles))  # ✅ siempre fuera del if
                self.campos[nombre] = rg
        # Contenido principal del formulario
            elif cfg["tipo"] == "textarea":
                self.campos[nombre] = TextField(
                    label=cfg.get("label", nombre.capitalize()),
                    hint_text=cfg.get("hint", ""),
                    multiline=True,
                    min_lines=cfg.get("min_lines", 3),
                    max_lines=cfg.get("max_lines", 6),
                    max_length=cfg.get("max_length", 500),
                )
            else:
                # ✅ tipo desconocido — crear un TextField genérico y loguear
                print(f"⚠️ Tipo de campo desconocido: '{cfg.get('tipo')}' para '{nombre}' — usando TextField genérico")
                self.campos[nombre] = TextField(
                    label=cfg.get("label", nombre.capitalize()),
                    hint_text=cfg.get("hint", "Tipo no reconocido"),
                    disabled=True  # ✅ deshabilitado para que no cause errores al obtener datos
                )

        self.content = Column(
            controls=list(self.campos.values()),
            alignment=MainAxisAlignment.CENTER,
            horizontal_alignment=CrossAxisAlignment.CENTER
        )

    def build(self):
        return self.content

    def obtener_datos(self):
        """Devuelve los datos limpios de los campos."""
        datos = {}
        for nombre, campo in self.campos.items():
            if nombre == "contraseña":
                valor = bcrypt.hashpw(campo.value.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                datos['contrasena'] = valor  # Guardar como string
            elif nombre == "nombre":
                datos['usuario'] = campo.value.strip() if campo.value else ""
            else:
                # ✅ Switch y Checkbox retornan bool, no string
                if hasattr(campo, "value"):
                    datos[nombre] = campo.value

        return datos

    def _abrir_picker(self, picker: FilePicker, cfg: dict):
        """✅ re-agrega el picker al overlay si se perdió y luego lo abre"""
        if picker not in self.page.overlay:
            self.page.overlay.append(picker)
            self.page.update()
        picker.pick_files(
            allow_multiple=cfg.get("allow_multiple", False),
            allowed_extensions=cfg.get("allowed_extensions", []),
            file_type=cfg.get("file_type", None)
        )

    def clean(self):
        try:
            for campo in self.campos.values():
                if hasattr(campo, "value"):
                    # ✅ resetear bool a False, strings a ""
                    if isinstance(campo.value, bool):
                        campo.value = False
                    else:
                        campo.value = ""
        except Exception as e:
            raise ValueError(f"{e}")