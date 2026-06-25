# Agenda Inteligente

Aplicación web completa para la gestión y organización personal de tareas, desarrollada con Flask, SQLite y Tailwind CSS.

## Características

- **Autenticación de Usuarios**: Registro, inicio y cierre de sesión con protección de rutas.
- **CRUD de Tareas**: Crear, leer, actualizar y eliminar tareas con título, descripción, fecha límite, prioridad, estado y categoría.
- **Botones Rápidos**: 
  - ✅ **Completar/Reabrir tarea con un solo clic**
  - ⏳ **Marcar tarea como en progreso con un solo clic**
- **Recordatorios Inteligentes**:
  - 📢 **Notificaciones Web**: Alertas emergentes en la esquina superior derecha cuando una tarea está a punto de vencer
  - 🔔 **Notificaciones Nativas**: Petición de permiso para usar el sistema de notificaciones del navegador
  - 📧 **Notificaciones por Email**: Recordatorios automáticos por correo electrónico (configurable)
- **Prioridades Visuales**: Badges de colores (rojo=alta, amarillo=media, verde=baja).
- **Calendario Interactivo**: Vista de calendario mensual, semanal y diaria usando FullCalendar.js.
- **Estadísticas**: Dashboard con gráficos (Chart.js) de tareas completadas vs pendientes, distribución por prioridad y categorías.
- **Filtros**: Filtrar tareas por estado, prioridad y fecha.
- **Diseño Moderno y Responsive**: Interfaz en modo oscuro, adaptable a cualquier dispositivo usando Tailwind CSS.
- **Fondo Animado**: Login y registro con fondo animado y diseño premium tipo SaaS.

## Stack Tecnológico

- **Backend**: Python + Flask
- **Base de Datos**: SQLite + SQLAlchemy (ORM)
- **Frontend**: HTML, CSS, JavaScript + Tailwind CSS
- **Autenticación**: Flask-Login + Werkzeug Security
- **Notificaciones por Email**: Flask-Mail
- **Tareas Programadas**: APScheduler
- **Librerías Externas**:
  - FullCalendar.js (calendario)
  - Chart.js (gráficos)

## Estructura del Proyecto

```
agendaia/
├── app/
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       └── main.js
│   ├── templates/
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard.html
│   │   ├── tareas.html
│   │   ├── nueva_tarea.html
│   │   ├── editar_tarea.html
│   │   ├── calendario.html
│   │   └── estadisticas.html
│   ├── __init__.py
│   ├── models.py
│   └── routes.py
├── instance/
│   └── agenda.db (se crea automáticamente)
├── run.py
├── requirements.txt
├── seed.py
├── README.md
└── .gitignore
```

## Instalación y Ejecución

### 1. Crear entorno virtual (opcional pero recomendado)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

Copia el archivo de ejemplo y configura tus datos:

```bash
# Copiar archivo de ejemplo
cp .env.example .env
```

Edita el archivo `.env` y configura tus credenciales de correo:
- `SECRET_KEY`: Clave secreta para Flask (puedes dejar la de ejemplo para desarrollo)
- `MAIL_SERVER`: Servidor SMTP (ej: smtp.gmail.com para Gmail)
- `MAIL_PORT`: Puerto SMTP (ej: 587 para TLS)
- `MAIL_USE_TLS`: True/False (usa TLS)
- `MAIL_USERNAME`: Tu correo electrónico
- `MAIL_PASSWORD`: Tu **contraseña de aplicación** (no tu contraseña normal de Gmail)
- `REMINDER_THRESHOLD`: Tiempo antes de enviar recordatorio (en minutos, default 30)

#### Configurar Gmail (Recomendado)
1. Habilita el acceso a apps menos seguras o crea una **contraseña de aplicación**:
   - Ve a tu Cuenta de Google > Seguridad
   - Habilita la **Verificación en dos pasos** (requerido)
   - Luego crea una **Contraseña de aplicación** (ej: AgendaInteligente)
2. Usa esa contraseña en `MAIL_PASSWORD` en tu `.env`

### 4. Poblar la base de datos con datos de prueba (opcional)

```bash
python seed.py
```

Esto creará dos usuarios de prueba:
- Email: `juan@example.com` | Contraseña: `123456`
- Email: `maria@example.com` | Contraseña: `123456`

### 5. Ejecutar la aplicación

```bash
python run.py
```

La aplicación estará disponible en `http://localhost:5000`

## Funcionalidades Principales

### Autenticación
- Registro de nuevos usuarios con validación de email único y contraseña segura (hash con pbkdf2:sha256)
- Inicio y cierre de sesión con Flask-Login
- Rutas privadas protegidas (solo accesibles si el usuario está autenticado)
- Fondo animado premium en login/registro

### Gestión de Tareas
- **Crear**: Formulario con campos obligatorios (título, fecha límite) y opcionales
- **Listar**: Vista de todas las tareas con filtros
- **Editar**: Actualizar cualquier campo de una tarea existente
- **Eliminar**: Eliminar tarea con confirmación
- **Botones Rápidos**: 
  - ✅ Completar/Reabrir tarea con un solo clic
  - ⏳ Marcar tarea como en progreso con un solo clic

### Dashboard
- Resumen de tareas (totales, completadas, en progreso, pendientes)
- Alertas de tareas próximas a vencer
- Últimas 5 tareas
- Notificaciones emergentes para recordatorios (sin recargar la página)

### Recordatorios
- **Web**: Notificaciones en la esquina superior derecha, revisadas cada 60 segundos
- **Nativas del Navegador**: Permiso para enviar notificaciones al sistema operativo
- **Email**: Recordatorios automáticos por correo electrónico usando APScheduler (revisa tareas cada 1 minuto)

### Calendario
- Vista mensual, semanal y diaria
- Eventos coloreados según prioridad
- Datos obtenidos desde API REST

### Estadísticas
- Gráfico de doughnut: tareas por estado
- Gráfico de barras: tareas por prioridad
- Gráfico de pie: tareas por categoría

## Validaciones

### Backend
- Campos obligatorios
- Formato de email válido
- Longitud mínima de contraseña (6 caracteres)
- Fechas límite no pueden estar en el pasado
- Email único por usuario

### Frontend
- Validación HTML5 (required, minlength, type)
- Validación de fecha mínima en JavaScript

## Comentarios del Código

### models.py
- Define los modelos `Usuario` y `Tarea` con SQLAlchemy
- Relación uno a muchos entre usuarios y tareas
- Usa `UserMixin` para integración con Flask-Login

### routes.py
- Contiene todas las rutas de la aplicación
- Manejo de autenticación (login, register, logout)
- CRUD de tareas con validaciones
- API REST para obtener tareas en formato JSON para el calendario

### templates/
- `base.html`: Plantilla base con navegación y recursos comunes
- Las demás plantillas extienden `base.html` y definen el contenido específico

## Control de Versiones

El proyecto incluye un `.gitignore` apropiado para Python y Flask. Para inicializar Git:

```bash
git init
git add .
git commit -m "Initial commit: Agenda Inteligente"
```
