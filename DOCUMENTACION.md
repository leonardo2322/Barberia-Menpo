# 💈 Barbería Menpo — Sistema de Gestión Desktop

Documentación técnica integral del sistema de escritorio **Barbería Menpo** desarrollado en **Python** y **Flet**.

---

## 🚀 1. Visión General del Sistema

**Barbería Menpo** es un software de escritorio para la administración operativa y financiera de barberías. Ofrece:
- **Gestión de Clientes, Barberos y Servicios**.
- **Agendamiento e Historial de Citas** con estados (*Confirmada, Pendiente, Cancelada, Finalizada*).
- **Módulo de Registro de Pagos y Caja**.
- **Panel de Estadísticas e Indicadores (KPIs)** en tiempo real.
- **Autenticación Real con Roles y Superusuario**.
- **Diseño 100% Responsivo y Adaptativo**.

---

## 🗄️ 2. Motor de Base de Datos (PostgreSQL)

El sistema utiliza **SQLModel / SQLAlchemy** compatible nativamente con **PostgreSQL**.

### ⚙️ Configuración (.env)
Crea o edita el archivo `.env` en la raíz del proyecto (`App_menpo/.env`):

```env
# Motor de Base de Datos
DB_ENGINE=postgresql

# Datos de conexión PostgreSQL
POSTGRES_USER=postgres
POSTGRES_PASSWORD=tu_contraseña
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=barberia_menpo

# Respaldo automático a SQLite si PostgreSQL no está disponible
ALLOW_SQLITE_FALLBACK=true
SQLITE_DB_PATH=test.db

# Superusuario Inicial
SUPERUSER_NAME=admin
SUPERUSER_PASSWORD=admin123
```

### 👑 Creación de Superusuario
Al iniciar la aplicación por primera vez (`create_db_and_tables()` en [init_db.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/db/init_db.py)), si no existe ningún usuario registrado, el sistema crea automáticamente el superusuario administrador inicial:
- **Usuario por defecto**: `admin`
- **Contraseña por defecto**: `admin123`

Además, en la pantalla de inicio de sesión existe el enlace **"¿Necesitas registrar un Superusuario?"** para crear administradores adicionales.

---

## 🧹 3. Limpieza de Código Legado (JSON / Productos)

Se aislaron y comentaron las clases y componentes pertenecientes a un proyecto anterior de catálogo JSON de productos:
1. **[App/creadorjs.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/App/creadorjs.py)**: Desactivado y documentado como legado.
2. **[services/json_services.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/services/json_services.py)**: Métodos del servicio JSON comentados.
3. **[config/form_data.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/config/form_data.py)**: Formularios de productos comentados y reemplazados por esquemas de Barbería (`cliente_form`, `barbero_form`, `servicio_form`).
4. **[App/dispatcher.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/App/dispatcher.py)**: Limpiado de referencias a `GeneradorItems` y `tabla_categorias`.

---

## 📐 4. Arquitectura UI Responsiva

Para solucionar los problemas de desbordamiento horizontal y rigidez en resoluciones bajas o ventanas redimensionadas, se aplicó una refactorización de layout en Flet:

1. **Uso de `ft.ResponsiveRow`**:
   - En **HomeView** ([home.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/App/views/home.py)), las tarjetas de indicadores KPI utilizan `col={"xs": 12, "sm": 6, "lg": 3}` para reordenarse automáticamente de 1 a 4 columnas según el tamaño de la ventana.
2. **Eliminación de cálculos rígidos en píxeles**:
   - `VistaBase` ([resizes.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/App/views/resizes.py)) calcula el ancho fluido basándose en el viewport (`page.width`) con límites mínimos de seguridad (`max(ancho, 600)`).
3. **Contenedores de Acción Adaptativos**:
   - `ContainerAccion` ([barra_acciones.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/config/barra_acciones.py)) cuenta con `wrap=True` y alineación fluida.

---

## 🔒 5. Seguridad y Autenticación

- **Encriptación de Contraseñas**: Se utilizan funciones bcrypt en [utils/security.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/utils/security.py) para encriptar y verificar hashes seguros.
- **Protección de Rutas**: En [main.py](file:///c:/Users/USUARIO/Desktop/barberia%20menpo/App_menpo/main.py), la navegación a `/Inicio` verifica que exista una sesión de usuario válida (`page.session.get("user_nombre")`); si no existe, redirige automáticamente a la pantalla de login `/`.
- **Cierre de Sesión Seguro**: El mediador expulsa las vistas y borra la sesión de forma limpia.

---

## 📁 6. Estructura de Archivos del Proyecto

```
App_menpo/
├── .env / .env.example      # Configuración de base de datos PostgreSQL
├── main.py                  # Punto de entrada y enrutamiento con protección
├── requirements.txt         # Dependencias (Flet, SQLModel, psycopg2, bcrypt)
├── DOCUMENTACION.md         # Documentación oficial del proyecto
├── App/
│   ├── dispatcher.py        # Mediador principal limpio de código legado
│   ├── creadorjs.py         # [LEGADO COMENTADO] Generador JSON descontinuado
│   └── views/               # Vistas de la aplicación
│       ├── home.py          # Dashboard responsivo con KPI y accesos rápidos
│       ├── agenda.py        # Calendario y citas por día, semana y mes
│       ├── agendar_cita.py  # Formulario y tabla de agendamiento
│       ├── estadisticas.py  # Gráficos y análisis financiero
│       ├── registros_completos.py # CRUD unificado por pestañas
│       └── resizes.py       # Clase base para redimensionamiento responsivo
├── config/
│   ├── config_db.py         # Configuración centralizada de PostgreSQL
│   ├── form_data.py         # Configuración de formularios
│   └── barra_acciones.py    # Barra de botones responsiva
├── db/
│   ├── init_db.py           # Conexión PostgreSQL con fallback a SQLite y seed
│   └── Base_model.py        # CRUD genérico para SQLModel
├── models/                  # Modelos de datos SQLModel
│   ├── model.py             # Modelo Usuario con roles y superusuario
│   ├── clientes.py          # Modelo Cliente
│   ├── barberos.py          # Modelo Barbero
│   ├── tipo_servicio.py     # Modelo Servicios
│   ├── citas.py             # Modelo Cita
│   └── pagos.py             # Modelo Pago
├── services/                # Servicios de negocio desacoplados
└── utils/
    ├── security.py          # Funciones de hashing bcrypt
    ├── dialogo.py           # Modales y alertas Flet
    └── Manager_errors.py    # Registro de errores en errores.log
```
