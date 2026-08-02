# ======================================================
# CONFIGURACIÓN DE FORMULARIOS — BARBERÍA MENPO
# ======================================================

usuario = {
    "nombre": {"tipo": "text", "label": "Nombre de usuario", "hint": "Ingrese el nombre de usuario"},
    "contraseña": {"tipo": "password", "label": "Contraseña", "hint": "Ingrese la contraseña"},
    "rol": {"tipo": "text", "label": "Rol", "hint": "admin / barber"},
}

cliente_form = {
    "nombre": {"tipo": "text", "label": "Nombre del Cliente", "hint": "Ej. Juan Pérez"},
    "telefono": {"tipo": "text", "label": "Teléfono / Celular", "hint": "Ej. +57 300 123 4567"},
    "email": {"tipo": "text", "label": "Correo Electrónico (Opcional)", "hint": "ejemplo@correo.com"},
}

barbero_form = {
    "nombre": {"tipo": "text", "label": "Nombre del Barbero", "hint": "Ej. Carlos Ruiz"},
    "telefono": {"tipo": "text", "label": "Teléfono", "hint": "Ej. +57 301 987 6543"},
    "activo": {"tipo": "switch", "label": "Barbero Activo", "value": True},
}

servicio_form = {
    "nombre_servicio": {"tipo": "text", "label": "Nombre del Servicio", "hint": "Ej. Corte Premium + Barba"},
    "precio": {"tipo": "text", "label": "Precio (COP)", "hint": "Ej. 25000"},
    "tiempo_estimado": {"tipo": "text", "label": "Tiempo Estimado (Minutos)", "hint": "Ej. 45"},
    "disponible": {"tipo": "switch", "label": "Servicio Disponible", "value": True},
}

# ======================================================
# CÓDIGO LEGADO DESACTIVADO (PROYECTO ANTERIOR CATALOGO JSON)
# ======================================================
# archivo_config_form = {
#     "ruta_del_Archivo": {
#         "tipo": "filepicker",
#         "allowed_extensions": ["js", "xcls"],
#         "label": "Ruta del Archivo"
#     }
# }
# archivo_edicion_form = { ... }
# seleccion_cate_form = { ... }
# insertar_producto_form = { ... }