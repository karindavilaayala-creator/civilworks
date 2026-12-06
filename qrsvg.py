"""Generador de códigos QR en SVG (usa el codificador QR incluido en ReportLab,
así no hace falta instalar ninguna librería extra)."""
from reportlab.graphics.barcode import qrencoder


def _make(texto):
    """Prueba versiones de QR de la 3 a la 20 hasta que el texto quepa."""
    for version in range(3, 21):
        try:
            qr = qrencoder.QRCode(version, qrencoder.QRErrorCorrectLevel.M)
            qr.addData(texto)
            qr.make()
            return qr
        except Exception:
            continue
    raise ValueError("Texto demasiado largo para el QR")


def matriz(texto):
    """Devuelve el QR como lista de listas de booleanos (array 2D)."""
    qr = _make(texto)
    n = qr.getModuleCount()
    return [[qr.isDark(f, c) for c in range(n)] for f in range(n)]


def svg(texto, color="#1a0626", fondo="#ffffff", borde=2):
    m = matriz(texto)
    n = len(m)
    total = n + borde * 2
    rects = []
    for f, fila in enumerate(m):
        c = 0
        while c < n:  # agrupa módulos oscuros consecutivos en un solo rectángulo
            if fila[c]:
                ini = c
                while c < n and fila[c]:
                    c += 1
                rects.append(f'<rect x="{ini + borde}" y="{f + borde}" width="{c - ini}" height="1"/>')
            else:
                c += 1
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {total}" shape-rendering="crispEdges">'
        f'<rect width="{total}" height="{total}" fill="{fondo}"/>'
        f'<g fill="{color}">{"".join(rects)}</g></svg>'
    )
