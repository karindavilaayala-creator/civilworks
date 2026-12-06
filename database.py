"""Capa de base de datos (SQLite 3 en modo WAL) del Sistema 12:
Civil Works ERP & BIM Integration Platform.

Crea automaticamente, para cada uno de los 20 modulos, las 3 tablas del
documento del proyecto:
    tbl_12_m{n}_base    (id, codigo, descripcion, estatus_id, created_at)
    tbl_12_m{n}_config  (id, parametro, valor, version)
    rel_12_m{n}_entidad (id, m{n}_id, usuario_id, fecha_asignacion, estado)
mas las tablas transversales: usuarios, estatus, tbl_12_m17_pdf_log,
tareas y notificaciones.
"""
import os
import sqlite3

from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "instance", "civilworks.db")

# ---------------------------------------------------------------- MODULOS
# (n, emoji, nombre oficial, prefijo de codigo, color)
_MODS = [
    (1, "⚙️", "Core & Configuración Central", "CFG", "#ff7ac8"),
    (2, "🏗️", "Operaciones & Procesos de Negocio", "OPE", "#ffb36b"),
    (3, "📡", "Telemetría & Monitoreo en Tiempo Real", "TEL", "#5ee7ff"),
    (4, "📦", "Logística, Kardex & Inventarios", "LOG", "#ffc857"),
    (5, "👷", "Gestión de Usuarios & Control de Accesos", "USR", "#ff9bd4"),
    (6, "🔍", "Auditoría & Trazabilidad Transaccional", "AUD", "#c7a0ff"),
    (7, "📅", "Planificación & Programación Operativa", "PLA", "#7aa2ff"),
    (8, "🔧", "Mantenimiento Preventivo & Correctivo", "MAN", "#ffa6a6"),
    (9, "🦺", "Calidad, Inocuidad & Seguridad HSEQ", "HSE", "#7bf0b0"),
    (10, "💰", "Finanzas Operativas & Costeo Analítico", "FIN", "#ffd86b"),
    (11, "🚚", "Gestión de Proveedores & Compras", "PRO", "#ff8f70"),
    (12, "🤝", "CRM, Venta & Atención a Clientes", "CRM", "#ff6fb5"),
    (13, "🌡️", "Integración de Sensores IoT & Dispositivos", "IOT", "#6ff2e0"),
    (14, "📁", "Gestión Documental & Expedientes Digitales", "DOC", "#b9a1ff"),
    (15, "🔄", "Automatización de Flujos de Trabajo", "AUT", "#8ad0ff"),
    (16, "🧾", "Facturación Electrónica & Impuestos", "FAC", "#ffe27a"),
    (17, "📄", "Generación de Reportes PDF Administrativos", "PDF", "#ff5fa8"),
    (18, "🖨️", "Impresión Térmica ESC/POS & Vouchers", "TER", "#ffb0d9"),
    (19, "🔐", "Trazabilidad QR & Validación Criptográfica", "QRC", "#9df0ff"),
    (20, "📊", "Analytics, Dashboards & Exportación", "ANA", "#d98cff"),
]
MODULOS = [dict(n=m[0], emoji=m[1], nombre=m[2], prefijo=m[3], color=m[4]) for m in _MODS]
MOD_BY_N = {m["n"]: m for m in MODULOS}

ESTATUS = [
    (1, "Activo", "#3ddc97"),
    (2, "En proceso", "#5ee7ff"),
    (3, "Pendiente", "#ffb703"),
    (4, "Completado", "#c084fc"),
    (5, "Anulado", "#ff4d6d"),
]

# ---------------------------------------------- datos semilla por modulo
SEED = {
    1: (["Configuración de obra Torre Miraflores", "Parámetros de moneda PEN/USD", "Catálogo de partidas presupuestales",
         "Calendario laboral y feriados", "Unidades de medida (m3, kg, und)", "Plantilla de contratos de obra"],
        [("moneda_base", "PEN"), ("igv_porcentaje", "18"), ("zona_horaria", "America/Lima")]),
    2: (["Vaciado de losa aligerada nivel 3", "Encofrado de columnas eje B", "Excavación masiva sótano 2",
         "Armado de acero en vigas V-101", "Instalación de ductos eléctricos piso 5", "Tarrajeo de muros fachada norte"],
        [("turno_inicio", "07:00"), ("max_cuadrillas", "12"), ("rendimiento_concreto_m3_dia", "45")]),
    3: (["Estación meteorológica obra norte", "Sensor de asentamiento torre A", "Medidor de vibración en pilotes",
         "Cámara de avance 360°", "Anemómetro de grúa torre", "Nivel freático pozo P-02"],
        [("frecuencia_lectura_seg", "30"), ("umbral_viento_kmh", "45"), ("retencion_dias", "90")]),
    4: (["Cemento Portland tipo I (bolsa 42.5 kg)", "Acero corrugado 5/8\" fy=4200", "Agregado grueso 3/4\"",
         "Ladrillo King Kong 18 huecos", "Tubería PVC 4\" desagüe", "Arena gruesa m3"],
        [("metodo_valuacion", "PMP"), ("stock_minimo_cemento", "200"), ("almacen_principal", "ALM-01")]),
    5: (["Ingeniero residente", "Maestro de obra", "Supervisor de seguridad",
         "Topógrafo", "Almacenero", "Administrador de obra"],
        [("min_longitud_clave", "8"), ("intentos_login", "5"), ("expira_sesion_min", "60")]),
    6: (["Modificación de presupuesto meta", "Cambio de cronograma Gantt", "Acceso a planos confidenciales",
         "Eliminación de partida 03.02", "Aprobación de valorización N°4", "Exportación de metrados"],
        [("nivel_log", "INFO"), ("retencion_meses", "36"), ("firma_hash", "SHA-256")]),
    7: (["Cronograma maestro 18 meses", "Look-ahead 3 semanas", "Programación de cuadrillas",
         "Ruta crítica de estructuras", "Sectorización de losas", "Tren de actividades de acabados"],
        [("horizonte_semanas", "3"), ("calendario", "Lun-Sab"), ("holgura_minima_dias", "2")]),
    8: (["Mantenimiento mezcladora 350 L", "Revisión grúa torre GT-60", "Cambio de aceite excavadora 320",
         "Calibración de estación total", "Mantenimiento de vibradora de concreto", "Reparación de compactadora"],
        [("intervalo_horas", "250"), ("tecnico_default", "Equipo mecánico"), ("alerta_dias", "7")]),
    9: (["Charla de seguridad de 5 minutos", "Inspección de arneses y líneas de vida", "IPERC trabajos en altura",
         "Prueba de resistencia concreto f'c 280", "Reporte de casi-accidente", "Auditoría ISO 45001"],
        [("norma", "ISO 45001 / 9001"), ("epp_obligatorio", "Casco, chaleco, botas"), ("meta_incidentes", "0")]),
    10: (["Valorización mensual N°5", "Costo directo de partida concreto", "Flujo de caja proyectado",
          "Control de gastos generales", "Adicional de obra N°2", "Cierre contable mensual"],
         [("centro_costo", "OBRA-12"), ("tipo_cambio", "3.75"), ("margen_objetivo", "12%")]),
    11: (["Aceros Arequipa S.A.", "UNACEM Cementos", "Ferretería El Constructor",
          "Alquiler de maquinaria Andes", "Concretos Premezclados Lima", "Agregados del Rímac"],
         [("plazo_pago_dias", "30"), ("cotizaciones_minimas", "3"), ("moneda", "PEN")]),
    12: (["Inmobiliaria Sol Naciente", "Proyecto Residencial Los Pinos", "Cotización edificio multifamiliar",
          "Seguimiento de postventa", "Licitación Gobierno Regional", "Contrato Constructora Pacífico"],
         [("moneda_preferida", "USD"), ("sla_respuesta_horas", "24"), ("canal", "Correo / WhatsApp")]),
    13: (["Sensor de temperatura de curado", "Sensor de humedad de suelo", "Acelerómetro de puente peatonal",
          "Gateway LoRaWAN de obra", "Medidor de consumo eléctrico", "Sensor de carga de grúa"],
         [("protocolo", "MQTT"), ("intervalo_seg", "60"), ("bateria_minima", "20%")]),
    14: (["Plano estructural E-01 rev.C", "Memoria de cálculo de cimentación", "Licencia de edificación",
          "Expediente técnico", "Actas de conformidad", "Especificaciones técnicas"],
         [("formato_permitido", "PDF, DWG, RVT"), ("version_control", "Sí"), ("tam_max_mb", "50")]),
    15: (["Flujo de aprobación de requisiciones", "Alerta de stock mínimo de cemento", "Aprobación de valorizaciones",
          "Aviso de vencimiento de SCTR", "Flujo de consultas RFI a planos", "Asignación automática de tareas"],
         [("motor", "Reglas basadas en eventos"), ("reintentos", "3"), ("notificar", "Sí")]),
    16: (["Factura F001-00041", "Boleta B001-00128", "Nota de crédito FC01-00003",
          "Guía de remisión T001-00077", "Detracción 12% servicios", "Retención de IGV"],
         [("serie_factura", "F001"), ("igv", "18%"), ("ose", "Proveedor autorizado SUNAT")]),
    17: (["Consolidado ejecutivo diario", "Trazabilidad y auditoría operativa", "Balance físico y Kardex",
          "Control HSEQ, alertas e incidencias", "Certificado de cumplimiento y calidad", "Estado financiero y costeo"],
         [("formato", "A4 vertical"), ("firma", "SHA-256 + QR"), ("marca_agua", "No")]),
    18: (["Voucher de despacho de concreto", "Ticket de pesaje de camión", "Vale de salida de almacén",
          "Voucher de caja chica", "Etiqueta de lote", "Ticket de ingreso a obra"],
         [("ancho_papel_mm", "80"), ("lenguaje", "ESC/POS"), ("corte_automatico", "Sí")]),
    19: (["QR de lote de concreto", "QR de equipo pesado", "QR de certificado de calidad",
          "Sello criptográfico SHA-256", "QR de acceso de personal", "QR de plano vigente"],
         [("algoritmo", "SHA-256"), ("nivel_correccion_qr", "M"), ("url_verificacion", "/verificar/<hash>")]),
    20: (["Dashboard de avance físico vs programado", "Curva S de la obra", "KPI de productividad",
          "Análisis de costos", "Indicadores HSEQ", "Exportación a Excel / CSV"],
         [("refresco_min", "15"), ("formato_export", "CSV UTF-8"), ("periodo_default", "Mensual")]),
}

TAREAS_SEED = [
    ("Revisar planos estructurales E-01", "Validar cuadro de columnas y vigas con el residente.", "alta", "#ff4d6d", "📐", "doing"),
    ("Cotizar acero corrugado", "Pedir 3 cotizaciones para 12 toneladas de fy=4200.", "media", "#ffb703", "🧱", "todo"),
    ("Programar vaciado de losa nivel 4", "Coordinar mixer, bomba y cuadrilla de vibrado.", "alta", "#ff7ac8", "🚧", "todo"),
    ("Charla de seguridad semanal", "Tema: trabajos en altura y uso de arnés.", "baja", "#3ddc97", "⛑️", "backlog"),
    ("Actualizar curva S", "Cargar avance real de la semana 14.", "media", "#5ee7ff", "📊", "backlog"),
    ("Mantenimiento de grúa torre", "Inspección mensual de cables y frenos.", "alta", "#c084fc", "🏗️", "backlog"),
    ("Entregar valorización N°4", "Enviado y aprobado por la supervisión.", "media", "#ffc857", "💰", "done"),
    ("Ensayo de resistencia del concreto", "Probetas a 28 días: f'c 280 cumple.", "baja", "#7bf0b0", "🧪", "done"),
]

NOTIFS_SEED = [
    ("¡Bienvenida a Civil Works!", "Tu galaxia de construcción está lista. Explora los 20 módulos.", "🌸"),
    ("Alerta de stock", "El cemento Portland llegó al stock mínimo (200 bolsas).", "📦"),
    ("Inspección programada", "Grúa torre GT-60: revisión mañana a las 7:00.", "🏗️"),
    ("Reporte disponible", "El Consolidado Ejecutivo Diario ya puede generarse en PDF.", "📄"),
]


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA journal_mode = WAL")
    return con


CORE_SQL = """
CREATE TABLE IF NOT EXISTS usuarios(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    rol TEXT NOT NULL DEFAULT 'Ingeniero',
    avatar TEXT NOT NULL DEFAULT '👷‍♀️',
    color TEXT NOT NULL DEFAULT '#ff4fa3',
    bio TEXT DEFAULT '',
    foto TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS estatus(
    id INTEGER PRIMARY KEY, nombre TEXT NOT NULL, color TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tbl_12_m17_pdf_log(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reporte_n INTEGER NOT NULL,
    reporte TEXT NOT NULL,
    hash_sha256 TEXT NOT NULL,
    usuario_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS tareas(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    titulo TEXT NOT NULL,
    descripcion TEXT DEFAULT '',
    prioridad TEXT NOT NULL DEFAULT 'media' CHECK(prioridad IN ('alta','media','baja')),
    color TEXT NOT NULL DEFAULT '#ff4fa3',
    emoji TEXT NOT NULL DEFAULT '🏗️',
    estado TEXT NOT NULL DEFAULT 'backlog' CHECK(estado IN ('backlog','todo','doing','done')),
    fecha_limite TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS notificaciones(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    titulo TEXT NOT NULL,
    mensaje TEXT DEFAULT '',
    emoji TEXT DEFAULT '🔔',
    leida INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
"""


def _module_sql(n):
    return f"""
CREATE TABLE IF NOT EXISTS tbl_12_m{n}_base(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT NOT NULL UNIQUE,
    descripcion TEXT NOT NULL,
    estatus_id INTEGER NOT NULL DEFAULT 1 REFERENCES estatus(id),
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS tbl_12_m{n}_config(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parametro TEXT NOT NULL,
    valor TEXT,
    version INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS rel_12_m{n}_entidad(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    m{n}_id INTEGER NOT NULL REFERENCES tbl_12_m{n}_base(id) ON DELETE CASCADE,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    fecha_asignacion TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    estado TEXT NOT NULL DEFAULT 'Activo'
);
CREATE INDEX IF NOT EXISTS ix_rel_m{n} ON rel_12_m{n}_entidad(m{n}_id);
"""


def init_db():
    con = get_conn()
    con.executescript(CORE_SQL)
    # Migración compatible con bases de datos creadas en versiones anteriores.
    user_cols = {r[1] for r in con.execute("PRAGMA table_info(usuarios)").fetchall()}
    if "foto" not in user_cols:
        con.execute("ALTER TABLE usuarios ADD COLUMN foto TEXT DEFAULT ''")
    for n in range(1, 21):
        con.executescript(_module_sql(n))
    con.commit()
    if con.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
        _seed(con)
    con.close()


def _seed(con):
    con.executemany("INSERT INTO estatus VALUES (?,?,?)", ESTATUS)
    users = [
        ("Admin Civil Works", "admin@civilworks.pe", "admin123", "Administradora de Obra", "👷‍♀️", "#ff4fa3",
         "Ingeniera civil apasionada por las estructuras, el concreto y las estrellas ✨"),
        ("Ing. Carlos Rojas", "carlos@civilworks.pe", "demo123", "Ingeniero Residente", "👨‍💼", "#5ee7ff", "Residente de obra."),
        ("Arq. Lucía Paredes", "lucia@civilworks.pe", "demo123", "Supervisora de Obra", "👩‍🔧", "#ffc857", "Supervisión y calidad."),
    ]
    for nombre, email, pw, rol, av, col, bio in users:
        con.execute(
            "INSERT INTO usuarios(nombre,email,password_hash,rol,avatar,color,bio) VALUES (?,?,?,?,?,?,?)",
            (nombre, email, generate_password_hash(pw), rol, av, col, bio))

    for n, (descs, configs) in SEED.items():
        pref = MOD_BY_N[n]["prefijo"]
        for i, d in enumerate(descs, 1):
            est = [1, 2, 4, 3, 1, 2][i - 1]
            con.execute(f"INSERT INTO tbl_12_m{n}_base(codigo,descripcion,estatus_id) VALUES (?,?,?)",
                        (f"{pref}-{i:03d}", d, est))
        for p, v in configs:
            con.execute(f"INSERT INTO tbl_12_m{n}_config(parametro,valor) VALUES (?,?)", (p, v))
        for i in range(1, 5):
            con.execute(
                f"INSERT INTO rel_12_m{n}_entidad(m{n}_id,usuario_id,fecha_asignacion,estado) VALUES (?,?,?,?)",
                (i, (i % 3) + 1, f"2026-11-{9 + i:02d} {7 + i:02d}:30:00", "Activo" if i != 4 else "Inactivo"))

    for t in TAREAS_SEED:
        con.execute("INSERT INTO tareas(usuario_id,titulo,descripcion,prioridad,color,emoji,estado) VALUES (1,?,?,?,?,?,?)", t)
    for t, m, e in NOTIFS_SEED:
        con.execute("INSERT INTO notificaciones(usuario_id,titulo,mensaje,emoji) VALUES (1,?,?,?)", (t, m, e))
    con.commit()


if __name__ == "__main__":
    init_db()
    print("Base de datos creada en", DB_PATH)
