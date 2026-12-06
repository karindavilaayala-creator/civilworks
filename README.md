# 🏗️ Civil Works ERP & BIM · Sistema 12 (Flask)
Proyecto final · Sector Construcción e Ingeniería Civil

## Ejecutar
```bash
pip install -r requirements.txt
python app.py          # abre http://127.0.0.1:5000
```
La base de datos SQLite (modo WAL) se crea sola en `instance/civilworks.db` con datos de ejemplo.

**Usuario demo:** `admin@civilworks.pe` / `admin123`  (también puedes registrarte)

## Qué incluye
| Requisito | Dónde está |
|---|---|
| 20 módulos con sus 3 tablas (`tbl_12_mN_base`, `tbl_12_mN_config`, `rel_12_mN_entidad`) | `database.py`, ruta `/modulo/<n>` (CRUD, búsqueda, CSV, impresión) |
| 10 reportes PDF (base + `tbl_12_m17_pdf_log` + rel) con hash SHA-256 y QR | `reports.py`, ruta `/reporte/<n>.pdf` |
| Validación criptográfica del QR | `/verificar/<hash>` |
| Impresión térmica ESC/POS y vouchers | `/modulo/<n>/voucher/<id>` y `/modulo/<n>/escpos/<id>.bin` |
| Fundamentos: variables, arrays, algoritmos (ejecutan en vivo) | `algoritmos.py`, página `/fundamentos` |
| Tareas y backlog Kanban, emojis, prioridades alta/media/baja, selector de color | `/tareas` |
| Notificaciones (campana animada + página) y perfil iluminado | `/notificaciones`, `/perfil` |
| Galaxia rosada, estrellas, corazones flotantes, brillos, logo luminoso, portada con borde inferior iluminado | `static/css/style.css`, `static/js/app.js`, `templates/portada.html` |

## Estructura
```
app.py  database.py  reports.py  algoritmos.py
templates/  static/css  static/js  instance/
```
Contraseñas con hash (Werkzeug), consultas parametrizadas y nombres de tabla validados contra la lista de 20 módulos.

\n## Organización MVC incorporada\n
- **Modelo:** `database.py` y la base SQLite administran la persistencia.
- **Vista:** `templates/dashboard.html` presenta el panel ejecutivo.
- **Controlador:** `controllers/dashboard_controller.py` prepara indicadores y datos para el dashboard.
- **Integración:** `app.py` conserva las rutas Flask y delega la preparación del panel al controlador.


## Arquitectura MVC por módulo (ULTRA PRO)

Los 20 módulos cuentan ahora con archivos independientes en las capas `models/`, `views/` y `controllers/`, identificados del `01` al `20`. Cada ruta `/modulo/<n>` delega la carga de datos al controlador específico y utiliza su plantilla de vista propia en `templates/modules/`. El CRUD existente conserva las tablas SQLite y las rutas de operación para mantener compatibilidad.

## Calendario

La ruta `/calendario` muestra un calendario mensual navegable y las fechas límite de las tareas del usuario autenticado. Las actividades aparecen automáticamente cuando se les asigna una fecha límite.

## Imagen principal

El banner cinematográfico de ingeniería se encuentra en `static/img/civilworks-hero.png` y se utiliza como fondo visual del panel ejecutivo y del calendario.

### Inicio rápido en Windows

Haz doble clic en `INICIAR_CIVIL_WORKS.bat`. El archivo prepara el entorno virtual, instala las dependencias declaradas y ejecuta Flask. También puedes iniciar manualmente con `python app.py`.


## Panel principal ULTRA PRO · Neón premium

- Banner panorámico propio de ingeniería civil en galaxia violeta/rosa.
- 20 tarjetas con ilustraciones SVG independientes y acceso directo a cada módulo.
- Reloj y fecha en tiempo real; calendario compacto con marcas de eventos y enlace a la agenda completa.
- Consulta meteorológica opcional por ciudad mediante Open-Meteo (no requiere clave API ni almacena la ciudad en el servidor).
- Indicadores de tareas, obras, notificaciones, reportes y ranking calculados desde SQLite.
- El módulo financiero muestra el volumen de registros disponible; no inventa importes porque la base actual no contiene importes financieros estructurados.
- Animaciones premium de reflejo, profundidad y elevación, con respeto por la preferencia de movimiento reducido del sistema.
