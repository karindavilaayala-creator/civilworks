"""FUNDAMENTOS DE PYTHON aplicados a Construcción e Ingeniería Civil.

Este archivo reúne ejemplos de:
  1. VARIABLES y tipos de datos (int, float, str, bool)
  2. ARRAYS (listas, matrices y comprensiones de lista)
  3. ALGORITMOS (ordenamiento burbuja, búsqueda binaria, cálculos con bucles)

La página /fundamentos del sistema ejecuta estas funciones en vivo y
muestra el código fuente que está debajo.
"""
import math


# ───────────────────────── 1. VARIABLES ─────────────────────────
def lab_variables(largo, ancho, alto, precio_m3):
    """Volumen y costo de concreto de un elemento (losa, zapata, viga...)."""
    nombre_elemento = "Losa maciza"          # str   -> texto
    unidades = 1                             # int   -> número entero
    volumen = largo * ancho * alto * unidades  # float -> número decimal
    costo = volumen * precio_m3              # float
    es_losa_gruesa = alto >= 0.20            # bool  -> verdadero / falso

    variables = {
        "nombre_elemento": nombre_elemento,
        "unidades": unidades,
        "largo": largo,
        "ancho": ancho,
        "alto": alto,
        "volumen": round(volumen, 3),
        "costo": round(costo, 2),
        "es_losa_gruesa": es_losa_gruesa,
    }
    # type(x).__name__ devuelve el nombre del tipo de cada variable
    tipos = {k: type(v).__name__ for k, v in variables.items()}
    return {"variables": variables, "tipos": tipos,
            "mensaje": f"{nombre_elemento}: {volumen:.2f} m³ → S/ {costo:,.2f}"}


# ───────────────────────── 2. ARRAYS ─────────────────────────
def lab_arrays(valores):
    """Estadística de resistencias f'c (kg/cm²) usando listas."""
    resistencias = list(valores)                  # array unidimensional
    n = len(resistencias)
    suma = 0
    for r in resistencias:                        # bucle for recorre el array
        suma += r
    promedio = suma / n
    ordenada = sorted(resistencias)               # no modifica el original
    mitad = n // 2
    mediana = ordenada[mitad] if n % 2 else (ordenada[mitad - 1] + ordenada[mitad]) / 2
    varianza = sum((r - promedio) ** 2 for r in resistencias) / n
    # Comprensión de lista: crea una lista nueva filtrando
    aprobadas = [r for r in resistencias if r >= 210]
    # Slicing (rebanado): los 3 valores más altos
    top3 = ordenada[-3:]

    # Array bidimensional (matriz): cargas en 3 pisos × 3 columnas (toneladas)
    cargas = [[12, 15, 11], [18, 20, 17], [25, 28, 24]]
    suma_por_piso = [sum(fila) for fila in cargas]
    transpuesta = [list(col) for col in zip(*cargas)]

    return {
        "n": n, "minimo": min(resistencias), "maximo": max(resistencias),
        "promedio": round(promedio, 2), "mediana": mediana,
        "desviacion": round(math.sqrt(varianza), 2),
        "ordenada": ordenada, "aprobadas": aprobadas, "top3": top3,
        "matriz": cargas, "suma_por_piso": suma_por_piso, "transpuesta": transpuesta,
    }


# ───────────────────────── 3. ALGORITMOS ─────────────────────────
def lab_burbuja(lista):
    """Ordenamiento burbuja. Devuelve cada pasada para poder animarla."""
    a = list(lista)
    pasos = [list(a)]
    comparaciones = 0
    n = len(a)
    for i in range(n - 1):
        hubo_cambio = False
        for j in range(n - 1 - i):
            comparaciones += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]   # intercambio
                hubo_cambio = True
        pasos.append(list(a))
        if not hubo_cambio:                       # ya está ordenada
            break
    return {"original": list(lista), "ordenada": a, "pasos": pasos,
            "comparaciones": comparaciones}


def lab_busqueda_binaria(lista, objetivo):
    """Búsqueda binaria: divide la lista ordenada a la mitad en cada paso."""
    datos = sorted(lista)
    izq, der = 0, len(datos) - 1
    pasos = []
    encontrado = -1
    while izq <= der:
        medio = (izq + der) // 2
        pasos.append({"izq": izq, "der": der, "medio": medio, "valor": datos[medio]})
        if datos[medio] == objetivo:
            encontrado = medio
            break
        if datos[medio] < objetivo:
            izq = medio + 1
        else:
            der = medio - 1
    return {"lista": datos, "objetivo": objetivo, "indice": encontrado, "pasos": pasos}


# Valores referenciales (didácticos) de ladrillos King Kong 18 huecos por m²
LADRILLOS_POR_M2 = {"soga": 39, "cabeza": 74}


def lab_metrado_muro(largo, alto, aparejo, precio_unidad, desperdicio=5):
    """Metrado de un muro de albañilería: área, ladrillos y costo."""
    area = largo * alto
    por_m2 = LADRILLOS_POR_M2[aparejo]
    ladrillos = area * por_m2
    ladrillos_con_desp = math.ceil(ladrillos * (1 + desperdicio / 100))
    millares = ladrillos_con_desp / 1000
    return {"area": round(area, 2), "por_m2": por_m2,
            "ladrillos": math.ceil(ladrillos), "con_desperdicio": ladrillos_con_desp,
            "millares": round(millares, 3), "costo": round(ladrillos_con_desp * precio_unidad, 2)}


# Bolsas de cemento por m³ de concreto (valores referenciales de enseñanza)
DOSIFICACION = {
    140: 7.01, 175: 8.43, 210: 9.73, 280: 11.5, 350: 13.34,
}


def lab_dosificacion(fc, volumen):
    """Materiales para un volumen de concreto según la resistencia f'c."""
    bolsas_m3 = DOSIFICACION[fc]            # diccionario: clave -> valor
    arena_m3 = 0.52 * volumen
    piedra_m3 = 0.53 * volumen
    agua_l = 185 * volumen
    return {"fc": fc, "volumen": volumen,
            "bolsas": math.ceil(bolsas_m3 * volumen), "bolsas_por_m3": bolsas_m3,
            "arena": round(arena_m3, 2), "piedra": round(piedra_m3, 2),
            "agua": round(agua_l, 0)}


LABS = {
    "variables": lab_variables,
    "arrays": lab_arrays,
    "burbuja": lab_burbuja,
    "binaria": lab_busqueda_binaria,
    "muro": lab_metrado_muro,
    "dosificacion": lab_dosificacion,
}
