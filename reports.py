"""Generador de los 10 reportes PDF (ReportLab).

Cada reporte N usa exactamente las tablas del documento del proyecto:
    tbl_12_m{N}_base, tbl_12_m17_pdf_log, rel_12_m{N}_entidad
y extrae: base.codigo, base.descripcion, base.estatus_id,
          log.hash_sha256, rel.fecha_asignacion
"""
import hashlib
import io
import json
import math
from datetime import datetime

from reportlab.graphics import renderPDF  # noqa: F401  (asegura renderizado de Drawing)
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

NAVY = colors.HexColor("#1a0b2e")
PINK = colors.HexColor("#ff4fa3")
PINK_L = colors.HexColor("#ffe3f2")
CYAN = colors.HexColor("#1aa6c4")
INK = colors.HexColor("#2b1740")
GREY = colors.HexColor("#7a6a8a")

REPORTES = {
    1: ("Consolidado Ejecutivo Diario", "Resumen gerencial de la configuración central y el estado general de la obra."),
    2: ("Trazabilidad & Auditoría Operativa", "Registro de procesos operativos con huella criptográfica para auditoría."),
    3: ("Balance Físico & Inventario Kardex", "Movimiento y saldo de materiales: cemento, acero, agregados y accesorios."),
    4: ("Control HSEQ, Alertas e Incidencias", "Seguimiento de seguridad, calidad y alertas de campo."),
    5: ("Certificado de Cumplimiento & Calidad", "Constancia de usuarios, accesos y cumplimiento de la normativa de obra."),
    6: ("Estado Financiero & Costeo Analítico", "Situación de costos, valorizaciones y control financiero de la obra."),
    7: ("Monitoreo IoT & Rendimiento de Equipos", "Programación y desempeño de equipos y sensores en campo."),
    8: ("Resumen de Despacho & Movimientos", "Mantenimientos, despachos y movimientos de maquinaria y materiales."),
    9: ("Liquidación de Tasas, Comisiones & Servicios", "Liquidación de calidad, tasas y servicios contratados."),
    10: ("Resumen Consolidado de KPI & Analytics", "Indicadores clave de desempeño económico y financiero del proyecto."),
}


def _datos(db, n):
    """Une base + rel (fecha_asignacion más reciente) + estatus."""
    rows = db.execute(f"""
        SELECT b.id, b.codigo, b.descripcion, b.estatus_id, e.nombre AS estatus, e.color AS color,
               (SELECT MAX(r.fecha_asignacion) FROM rel_12_m{n}_entidad r WHERE r.m{n}_id = b.id) AS fecha_asignacion
        FROM tbl_12_m{n}_base b JOIN estatus e ON e.id = b.estatus_id
        ORDER BY b.id""").fetchall()
    return [dict(r) for r in rows]


def qr_flowable(texto, size=34 * mm):
    w = QrCodeWidget(texto, barLevel="M")
    x0, y0, x1, y1 = w.getBounds()
    d = Drawing(size, size, transform=[size / (x1 - x0), 0, 0, size / (y1 - y0), 0, 0])
    d.add(w)
    return d


def _header_footer(titulo):
    def deco(c, doc):
        w, h = A4
        c.saveState()
        c.setFillColor(NAVY)
        c.rect(0, h - 32 * mm, w, 32 * mm, fill=1, stroke=0)
        c.setFillColor(PINK)
        c.rect(0, h - 33.4 * mm, w, 1.4 * mm, fill=1, stroke=0)
        # logo hexagonal
        cx, cy, r = 24 * mm, h - 16 * mm, 9 * mm
        pts = [(cx + r * math.cos(math.radians(60 * i + 30)), cy + r * math.sin(math.radians(60 * i + 30))) for i in range(6)]
        p = c.beginPath()
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        p.close()
        c.setStrokeColor(PINK)
        c.setLineWidth(1.8)
        c.setFillColor(colors.HexColor("#3a1458"))
        c.drawPath(p, fill=1, stroke=1)
        c.setStrokeColor(colors.white)
        c.setLineWidth(1.1)
        c.rect(cx - 5 * mm, cy - 5 * mm, 4 * mm, 8 * mm, fill=0)     # edificio
        c.rect(cx - 0.5 * mm, cy - 5 * mm, 3.4 * mm, 5 * mm, fill=0)
        c.line(cx + 4 * mm, cy - 5 * mm, cx + 4 * mm, cy + 5 * mm)  # grúa
        c.line(cx + 0.5 * mm, cy + 5 * mm, cx + 6 * mm, cy + 5 * mm)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 17)
        c.drawString(38 * mm, h - 15 * mm, "CIVILWORKS ERP & BIM")
        c.setFont("Helvetica", 9)
        c.setFillColor(colors.HexColor("#ffb8dd"))
        c.drawString(38 * mm, h - 21 * mm, "Sistema 12 · Construcción e Ingeniería Civil")
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawRightString(w - 15 * mm, h - 15 * mm, titulo[:48])
        # pie
        c.setStrokeColor(PINK)
        c.setLineWidth(0.8)
        c.line(15 * mm, 14 * mm, w - 15 * mm, 14 * mm)
        c.setFillColor(GREY)
        c.setFont("Helvetica", 7.5)
        c.drawString(15 * mm, 9.5 * mm, "Documento generado automáticamente · valide su integridad con el código QR")
        c.drawRightString(w - 15 * mm, 9.5 * mm, f"Página {doc.page}")
        c.restoreState()
    return deco


def build(db, n, usuario, base_url):
    """Genera el PDF del reporte n; registra la emisión en tbl_12_m17_pdf_log."""
    nombre, descripcion = REPORTES[n]
    filas = _datos(db, n)
    ahora = datetime.now()

    # Historial previo de emisiones (log.hash_sha256)
    previos = db.execute(
        "SELECT hash_sha256, created_at FROM tbl_12_m17_pdf_log WHERE reporte_n=? ORDER BY id DESC LIMIT 5", (n,)
    ).fetchall()

    # Huella SHA-256 de datos + reporte + instante de emisión
    payload = json.dumps({"reporte": n, "filas": filas, "ts": ahora.isoformat(), "usuario": usuario["id"]},
                         sort_keys=True, ensure_ascii=False)
    sha = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    db.execute("INSERT INTO tbl_12_m17_pdf_log(reporte_n,reporte,hash_sha256,usuario_id) VALUES (?,?,?,?)",
               (n, nombre, sha, usuario["id"]))
    db.commit()

    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=19, textColor=NAVY, alignment=0, spaceAfter=2)
    sub = ParagraphStyle("sub", parent=ss["Normal"], fontSize=9.5, textColor=GREY, leading=13)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, textColor=PINK, spaceBefore=10, spaceAfter=4)
    cell = ParagraphStyle("cell", parent=ss["Normal"], fontSize=8.6, leading=11, textColor=INK)
    cellb = ParagraphStyle("cellb", parent=cell, fontName="Helvetica-Bold")
    mono = ParagraphStyle("mono", parent=ss["Normal"], fontName="Courier", fontSize=8, leading=10.5, textColor=NAVY)

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=40 * mm, bottomMargin=20 * mm,
                            title=f"Reporte {n}: {nombre}", author="Civil Works ERP & BIM")
    st = []
    st.append(Paragraph(f"Reporte {n}: {nombre}", h1))
    st.append(Paragraph(descripcion, sub))
    st.append(Paragraph(
        f"<b>Emitido por:</b> {usuario['nombre']} ({usuario['rol']}) &nbsp;·&nbsp; <b>Fecha:</b> {ahora:%d/%m/%Y %H:%M} "
        f"&nbsp;·&nbsp; <b>Origen:</b> tbl_12_m{n}_base, rel_12_m{n}_entidad, tbl_12_m17_pdf_log", sub))
    st.append(Spacer(1, 6 * mm))

    # KPIs
    por_est = {}
    for f in filas:
        por_est[f["estatus"]] = por_est.get(f["estatus"], 0) + 1
    kp = [("Registros", len(filas)), ("Activos", por_est.get("Activo", 0)), ("En proceso", por_est.get("En proceso", 0)),
          ("Pendientes", por_est.get("Pendiente", 0)), ("Completados", por_est.get("Completado", 0))]
    kt = Table([[Paragraph(f'<font size="17" color="#ff4fa3"><b>{v}</b></font>', ParagraphStyle("k", alignment=1)) for _, v in kp],
                [Paragraph(f'<font size="7.5" color="#7a6a8a">{k.upper()}</font>', ParagraphStyle("k2", alignment=1)) for k, _ in kp]],
               colWidths=[36 * mm] * 5)
    kt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PINK_L), ("BOX", (0, 0), (-1, -1), 0.6, PINK),
                            ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.white), ("TOPPADDING", (0, 0), (-1, 0), 6),
                            ("BOTTOMPADDING", (0, 1), (-1, 1), 6)]))
    st.append(kt)

    # Detalle
    st.append(Paragraph("Detalle de registros", h2))
    data = [[Paragraph(f"<font color='white'><b>{t}</b></font>", cell) for t in ("N°", "Código", "Descripción", "Estatus", "Fecha de asignación")]]
    estilos = [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
               ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fff5fa")]),
               ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor("#e8c9dc")), ("BOX", (0, 0), (-1, -1), 0.6, PINK),
               ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    for i, f in enumerate(filas, 1):
        data.append([Paragraph(str(i), cell), Paragraph(f["codigo"], cellb), Paragraph(f["descripcion"], cell),
                     Paragraph(f"<font color='{f['color']}'><b>&#8226;</b></font> {f['estatus']}", cell),
                     Paragraph(f["fecha_asignacion"] or "—", cell)])
    if not filas:
        data.append([Paragraph("Sin registros", cell), "", "", "", ""])
    t = Table(data, colWidths=[10 * mm, 24 * mm, 76 * mm, 29 * mm, 41 * mm], repeatRows=1)
    t.setStyle(TableStyle(estilos))
    st.append(t)

    # Historial de emisiones
    st.append(Paragraph("Historial de emisiones (tbl_12_m17_pdf_log)", h2))
    if previos:
        hd = [[Paragraph("<font color='white'><b>Fecha</b></font>", cell), Paragraph("<font color='white'><b>Hash SHA-256</b></font>", cell)]]
        for p in previos:
            hd.append([Paragraph(p["created_at"], cell), Paragraph(p["hash_sha256"][:40] + "…", mono)])
        ht = Table(hd, colWidths=[40 * mm, 140 * mm])
        ht.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), CYAN), ("BOX", (0, 0), (-1, -1), 0.5, CYAN),
                                ("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor("#bfe9f2"))]))
        st.append(ht)
    else:
        st.append(Paragraph("Esta es la primera emisión registrada de este reporte.", sub))

    # Sello de integridad
    url = f"{base_url.rstrip('/')}/verificar/{sha}"
    sello = Table([[qr_flowable(url),
                    [Paragraph("<b>SELLO DE INTEGRIDAD · SHA-256</b>", ParagraphStyle("s", fontSize=9, textColor=PINK, fontName="Helvetica-Bold", spaceAfter=3)),
                     Paragraph(sha[:32], mono), Paragraph(sha[32:], mono), Spacer(1, 3),
                     Paragraph("Escanee el código QR para validar que este documento fue emitido por el sistema "
                               "y que los datos no fueron alterados.", sub)]]],
                  colWidths=[40 * mm, 140 * mm])
    sello.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1, PINK), ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fff5fa")),
                               ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 6)]))
    st.append(Spacer(1, 6 * mm))
    st.append(KeepTogether([sello]))

    deco = _header_footer(f"Reporte {n}")
    doc.build(st, onFirstPage=deco, onLaterPages=deco)
    return buf.getvalue(), sha
