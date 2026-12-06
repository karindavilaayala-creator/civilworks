"""Impresión térmica ESC/POS (módulo 18).

Construye los bytes que entiende una impresora térmica de 58/80 mm y una
vista previa en texto para mostrarla en pantalla. No requiere librerías extra.
"""
import socket

ESC = b"\x1b"
GS = b"\x1d"
CODEPAGE = "cp858"  # soporta tildes y ñ


class Ticket:
    def __init__(self, columnas=42):
        self.cols = columnas
        self.buf = bytearray(ESC + b"@" + ESC + b"t" + bytes([19]))  # init + codepage 858
        self.preview = []  # lista de (alineación, negrita, grande, texto)

    # ---- utilidades internas
    def _enc(self, s):
        return s.encode(CODEPAGE, errors="replace")

    def _align(self, a):
        self.buf += ESC + b"a" + bytes([{"left": 0, "center": 1, "right": 2}[a]])

    # ---- API pública
    def texto(self, s, align="left", bold=False, grande=False):
        self._align(align)
        self.buf += ESC + b"E" + bytes([1 if bold else 0])
        self.buf += GS + b"!" + bytes([0x11 if grande else 0x00])
        self.buf += self._enc(s) + b"\n"
        self.buf += GS + b"!" + b"\x00" + ESC + b"E" + b"\x00"
        self.preview.append((align, bold, grande, s))

    def linea(self, car="-"):
        self.texto(car * self.cols)

    def par(self, izq, der):
        """Dos columnas: texto a la izquierda y valor a la derecha."""
        espacio = max(1, self.cols - len(izq) - len(der))
        self.texto(izq + " " * espacio + der)

    def qr(self, datos, tamano=6):
        d = datos.encode("ascii", errors="replace")
        self._align("center")
        self.buf += GS + b"(k" + bytes([4, 0, 0x31, 0x41, 0x32, 0x00])  # modelo 2
        self.buf += GS + b"(k" + bytes([3, 0, 0x31, 0x43, tamano])       # tamaño módulo
        self.buf += GS + b"(k" + bytes([3, 0, 0x31, 0x45, 0x31])         # corrección M
        n = len(d) + 3
        self.buf += GS + b"(k" + bytes([n % 256, n // 256, 0x31, 0x50, 0x30]) + d
        self.buf += GS + b"(k" + bytes([3, 0, 0x31, 0x51, 0x30]) + b"\n"
        self.preview.append(("center", False, False, "[ CÓDIGO QR ]"))

    def cortar(self):
        self.buf += b"\n\n\n" + GS + b"V" + bytes([66, 3])

    def bytes(self):
        return bytes(self.buf)

    def preview_html_lines(self):
        out = []
        for align, bold, grande, s in self.preview:
            out.append({"align": align, "bold": bold, "grande": grande, "texto": s})
        return out


def voucher(modulo, registro, usuario, url_verificacion, columnas=42):
    """Arma el voucher de un registro. `registro` es un sqlite3.Row."""
    t = Ticket(columnas)
    t.texto("CIVIL WORKS ERP", "center", bold=True, grande=True)
    t.texto("Construccion e Ingenieria Civil", "center")
    t.linea("=")
    t.texto(f"MODULO {modulo['n']}", "center", bold=True)
    t.texto(modulo["nombre"][:columnas], "center")
    t.linea()
    t.par("Codigo:", registro["codigo"])
    t.par("Estatus:", registro["estatus"])
    t.par("Fecha:", str(registro["created_at"])[:16])
    t.linea()
    # Descripción con salto de línea manual cada `columnas` caracteres
    desc = registro["descripcion"]
    for i in range(0, len(desc), columnas):
        t.texto(desc[i:i + columnas])
    t.linea()
    t.par("Emitido por:", usuario["nombre"][:columnas - 14])
    t.linea("=")
    t.qr(url_verificacion)
    t.texto("Escanee para validar", "center")
    t.texto("Gracias por construir con nosotros", "center", bold=True)
    t.cortar()
    return t


def enviar_a_impresora(ip, datos, puerto=9100, timeout=3):
    """Envía los bytes a una impresora de red (puerto RAW 9100)."""
    with socket.create_connection((ip, puerto), timeout=timeout) as s:
        s.sendall(datos)
