"""Definición de los 20 módulos y 10 reportes del SISTEMA 12
(Civil Works ERP & BIM Integration Platform).

Aquí se usan listas y diccionarios de Python (arrays) para describir
todo el sistema. Los demás archivos recorren estas estructuras con bucles
para crear tablas, menús, datos de ejemplo y reportes.
"""

# Cada módulo: número, nombre oficial, emoji, color, resumen y registros de ejemplo
MODULOS = [
    dict(n=1, nombre="Core & Configuración Central", emoji="⚙️", color="#ff4fa3",
         resumen="Parámetros globales de la obra, catálogos y datos maestros.",
         items="Parámetros generales de obra|Catálogo de unidades de medida|Calendario laboral y feriados|Moneda y tipo de cambio|Parámetros de impuestos IGV|Plantilla de partidas presupuestarias"),
    dict(n=2, nombre="Operaciones & Procesos de Negocio", emoji="🏗️", color="#ff7ab8",
         resumen="Ejecución diaria de partidas: excavación, concreto, acero y acabados.",
         items="Excavación de zanjas para cimentación|Vaciado de concreto f'c=280 kg/cm²|Encofrado de columnas|Armado de acero corrugado|Tarrajeo de muros interiores|Instalación de tuberías sanitarias"),
    dict(n=3, nombre="Telemetría & Monitoreo en Tiempo Real", emoji="📡", color="#b46bff",
         resumen="Lecturas en vivo de sensores y cámaras de avance de obra.",
         items="Sensor de temperatura de fraguado|Estación meteorológica de obra|Monitor de vibración en grúa|Medidor de nivel freático|Cámara de avance en tiempo real|Anemómetro de torre grúa"),
    dict(n=4, nombre="Logística, Kardex & Inventarios", emoji="📦", color="#ff9e7a",
         resumen="Control de entradas, salidas y saldo de materiales en almacén.",
         items="Cemento Portland Tipo I (bolsas)|Fierro corrugado de 5/8 pulgadas|Ladrillo King Kong 18 huecos|Arena gruesa (m³)|Piedra chancada de 1/2 pulgada|Madera para encofrado"),
    dict(n=5, nombre="Gestión de Usuarios & Control de Accesos", emoji="🔐", color="#6be4ff",
         resumen="Roles, permisos y usuarios del equipo de obra.",
         items="Rol: Ingeniero Residente|Rol: Supervisor HSEQ|Rol: Maestro de obra|Rol: Almacenero|Rol: Ingeniero de costos|Rol: Topógrafo"),
    dict(n=6, nombre="Auditoría & Trazabilidad Transaccional", emoji="🕵️", color="#d88bff",
         resumen="Bitácora inalterable de cambios y aprobaciones.",
         items="Cambio de partida aprobado|Ajuste de metrado registrado|Ingreso de material a almacén|Modificación de cronograma|Aprobación de valorización|Cierre de cuaderno de obra"),
    dict(n=7, nombre="Planificación & Programación Operativa", emoji="📅", color="#ff5fa0",
         resumen="Cronogramas, look-ahead, ruta crítica y curva S.",
         items="Cronograma Gantt - etapa de cimentación|Look-ahead semanal|Programación de vaciado de losa|Ruta crítica de estructuras|Sectorización de frentes de trabajo|Curva S planificada"),
    dict(n=8, nombre="Mantenimiento Preventivo & Correctivo", emoji="🛠️", color="#ffb26b",
         resumen="Cuidado de maquinaria pesada y equipos de obra.",
         items="Mantenimiento de mezcladora 9p3|Revisión de torre grúa|Cambio de aceite de excavadora|Calibración de vibrador de concreto|Inspección de andamios|Reparación de compactadora"),
    dict(n=9, nombre="Calidad, Inocuidad & Seguridad HSEQ", emoji="⛑️", color="#ffd166",
         resumen="Seguridad, salud, ambiente y calidad en cada frente.",
         items="Charla de seguridad de 5 minutos|Ensayo de resistencia a compresión|Inspección de arneses y EPP|Reporte de incidente sin lesión|Control de slump del concreto|Auditoría ISO 45001"),
    dict(n=10, nombre="Finanzas Operativas & Costeo Analítico", emoji="💰", color="#7dffb0",
         resumen="Valorizaciones, flujo de caja y análisis de precios unitarios.",
         items="Valorización mensual N° 03|Costo directo de partida de concreto|Flujo de caja proyectado|Gastos generales fijos|Análisis de precios unitarios|Retención de fondo de garantía"),
    dict(n=11, nombre="Gestión de Proveedores & Compras", emoji="🚚", color="#ff8fb0",
         resumen="Evaluación de proveedores, cotizaciones y órdenes de compra.",
         items="Cementos y Aceros del Sur SAC|Ferretería Industrial Andina|Alquiler de Maquinaria Pesada|Concretera Premix Perú|Transportes Rápidos Civil|Distribuidora de Acabados"),
    dict(n=12, nombre="CRM, Venta & Atención a Clientes", emoji="🤝", color="#ff6fd8",
         resumen="Clientes, cotizaciones y seguimiento postventa.",
         items="Cliente: Inmobiliaria Horizonte|Cotización de edificio multifamiliar|Seguimiento de venta de departamentos|Reclamo por acabados|Cliente: Municipalidad Distrital|Visita comercial a obra"),
    dict(n=13, nombre="Integración de Sensores IoT & Dispositivos", emoji="📶", color="#7be0ff",
         resumen="Gateways, sensores y dispositivos conectados a la obra.",
         items="Gateway LoRa de obra norte|Sensor de humedad de suelo|Celda de carga en grúa|GPS de maquinaria|Inclinómetro de talud|Sensor de ruido ambiental"),
    dict(n=14, nombre="Gestión Documental & Expedientes Digitales", emoji="🗂️", color="#c79bff",
         resumen="Planos, memorias, licencias y actas en un solo expediente.",
         items="Expediente técnico - planos estructurales|Memoria de cálculo estructural|Licencia de construcción|Estudio de mecánica de suelos|Acta de entrega de terreno|Protocolo de pruebas de concreto"),
    dict(n=15, nombre="Automatización de Flujos de Trabajo", emoji="🤖", color="#ff9ad5",
         resumen="Reglas automáticas, alertas y aprobaciones encadenadas.",
         items="Aprobación de requerimientos de compra|Flujo de valorización|Alerta por stock mínimo|Aviso de vencimiento de EPP|Escalamiento de incidentes|Cierre automático de órdenes"),
    dict(n=16, nombre="Facturación Electrónica & Impuestos", emoji="🧾", color="#9dffd0",
         resumen="Comprobantes electrónicos, detracciones e IGV.",
         items="Factura E001-0001|Factura E001-0002|Boleta B001-0010|Nota de crédito BC01-0001|Detracción SPOT 4%|Liquidación de IGV mensual"),
    dict(n=17, nombre="Generación de Reportes PDF Administrativos", emoji="📄", color="#ff4fa3",
         resumen="Centro de 10 reportes PDF con hash SHA-256 y registro en bitácora.",
         items="Reporte consolidado diario|Auditoría operativa semanal|Kardex mensual|Informe HSEQ|Certificado de calidad|Estado financiero trimestral"),
    dict(n=18, nombre="Impresión Térmica ESC/POS & Vouchers", emoji="🖨️", color="#ffa6d9",
         resumen="Vouchers y tickets para impresoras térmicas de 58/80 mm.",
         items="Voucher de ingreso a almacén|Voucher de salida de materiales|Ticket de pesaje de volquete|Vale de combustible|Ticket de asistencia de personal|Voucher de caja chica"),
    dict(n=19, nombre="Trazabilidad QR & Validación Criptográfica", emoji="🔳", color="#a8f0ff",
         resumen="Códigos QR firmados con HMAC-SHA256 para validar documentos.",
         items="QR de lote de concreto|QR de ensayo de probeta|QR de activo: torre grúa|QR de entrega de EPP|QR de plano aprobado|QR de acta de conformidad"),
    dict(n=20, nombre="Analytics, Dashboards & Exportación", emoji="📊", color="#ff7ac9",
         resumen="Indicadores clave (KPI), gráficos y exportación a CSV.",
         items="KPI de avance físico vs. programado|KPI de costo real vs. presupuesto|Dashboard de seguridad|Índice de rendimiento de cuadrillas|Exportación a Excel (CSV)|Mapa de calor de incidencias"),
]

# Los 10 reportes PDF: el reporte N toma datos del módulo N
REPORTES = [
    dict(n=1, nombre="Consolidado Ejecutivo Diario", emoji="📋",
         alcance="Resumen ejecutivo del día: configuración central, estatus de registros y asignaciones del equipo."),
    dict(n=2, nombre="Trazabilidad & Auditoría Operativa", emoji="🕵️",
         alcance="Procesos operativos ejecutados con su trazabilidad y responsables asignados."),
    dict(n=3, nombre="Balance Físico & Inventario Kardex", emoji="📦",
         alcance="Telemetría y monitoreo con balance físico para conciliar el inventario de obra."),
    dict(n=4, nombre="Control HSEQ, Alertas e Incidencias", emoji="⛑️",
         alcance="Logística, alertas y control de incidencias que afectan la seguridad en obra."),
    dict(n=5, nombre="Certificado de Cumplimiento & Calidad", emoji="🏅",
         alcance="Certifica el cumplimiento de roles, accesos y estándares de calidad del proyecto."),
    dict(n=6, nombre="Estado Financiero & Costeo Analítico", emoji="💰",
         alcance="Movimientos auditables que sustentan el estado financiero y el costeo analítico."),
    dict(n=7, nombre="Monitoreo IoT & Rendimiento de Equipos", emoji="📡",
         alcance="Planificación operativa y rendimiento de equipos monitoreados por sensores IoT."),
    dict(n=8, nombre="Resumen de Despacho & Movimientos", emoji="🚚",
         alcance="Mantenimiento y movimientos de maquinaria y materiales despachados a los frentes."),
    dict(n=9, nombre="Liquidación de Tasas, Comisiones & Servicios", emoji="🧮",
         alcance="Registros de calidad y seguridad que originan tasas, comisiones y servicios a liquidar."),
    dict(n=10, nombre="Resumen Consolidado de KPI & Analytics", emoji="📊",
         alcance="Indicadores clave de desempeño del proyecto consolidados para la gerencia."),
]

# Estatus (tabla de catálogo)
ESTATUS = [
    (1, "Activo", "#35d07f", "🟢"),
    (2, "En proceso", "#ffb020", "🟡"),
    (3, "Pendiente", "#b46bff", "🟣"),
    (4, "Completado", "#5ee7ff", "✅"),
    (5, "Anulado", "#ff3b6b", "⛔"),
]

# Emojis disponibles para las tareas
EMOJIS_TAREA = ["🏗️", "🧱", "⛑️", "📐", "🌉", "🏢", "🚧", "⚙️", "🔩", "🪜", "🚜", "🏠",
                "📋", "📅", "💰", "🧾", "🔥", "💡", "✅", "⚠️", "🔍", "💖", "⭐", "🚀"]

COLUMNAS = [
    ("backlog", "📥 Backlog"),
    ("por_hacer", "📝 Por hacer"),
    ("en_progreso", "🔨 En progreso"),
    ("revision", "🔍 Revisión"),
    ("hecho", "✅ Hecho"),
]


def get_modulo(n):
    """Devuelve el diccionario del módulo n (1..20) o None."""
    if 1 <= n <= len(MODULOS):
        return MODULOS[n - 1]
    return None


def get_reporte(n):
    if 1 <= n <= len(REPORTES):
        return REPORTES[n - 1]
    return None
