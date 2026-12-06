"""Fundamentos de programación aplicados a Ingeniería Civil:
variables, arrays (listas/diccionarios/matrices) y algoritmos.
Cada función se ejecuta en el servidor y su código fuente se muestra en la
página 'Fundamentos' para fines didácticos."""


# ------------------------------------------------------------ VARIABLES
def calcular_concreto(largo, ancho, espesor, precio_m3):
    """Variables: volumen de concreto de una losa y su costo."""
    volumen = largo * ancho * espesor            # float (m3)
    bolsas_por_m3 = 9.73                         # f'c = 210 kg/cm2
    bolsas = volumen * bolsas_por_m3
    desperdicio = 0.05                           # 5 %
    volumen_pedido = volumen * (1 + desperdicio)
    costo = volumen_pedido * precio_m3
    es_viable = costo < 50000                    # bool
    return {
        "volumen_m3": round(volumen, 3),
        "volumen_con_desperdicio_m3": round(volumen_pedido, 3),
        "bolsas_cemento": round(bolsas, 1),
        "costo_total": round(costo, 2),
        "presupuesto_ok": es_viable,
        "tipos": {"largo": type(largo).__name__, "proyecto": type("Torre A").__name__,
                  "pisos": type(12).__name__, "es_viable": type(es_viable).__name__},
    }


# --------------------------------------------------------------- ARRAYS
def analizar_array(valores):
    """Arrays: lista de costos, estadística y matriz de metrados."""
    costos = list(valores)                        # lista (array dinámico)
    resumen = {
        "lista": costos,
        "cantidad": len(costos),
        "suma": round(sum(costos), 2),
        "promedio": round(sum(costos) / len(costos), 2),
        "maximo": max(costos),
        "minimo": min(costos),
        "primeros_3": costos[:3],                 # slicing
        "ultimos_2": costos[-2:],
        "ordenados": sorted(costos, reverse=True),
    }
    partidas = {"Concreto": 120.5, "Acero": 3400, "Encofrado": 310}   # diccionario
    matriz = [[c * i for i in (1, 2, 3)] for c in costos[:3]]         # matriz 2D
    resumen["diccionario"] = partidas
    resumen["matriz"] = matriz
    return resumen


# ---------------------------------------------------------- ALGORITMOS
def burbuja(arreglo):
    """Algoritmo de ordenamiento burbuja (O(n²)) con registro de pasos."""
    a = list(arreglo)
    pasos = [list(a)]
    n = len(a)
    for i in range(n - 1):
        hubo_cambio = False
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                hubo_cambio = True
                pasos.append(list(a))
        if not hubo_cambio:
            break
    return {"ordenado": a, "pasos": pasos, "intercambios": len(pasos) - 1}


def busqueda_binaria(arreglo, objetivo):
    """Búsqueda binaria (O(log n)) sobre un arreglo ordenado."""
    a = sorted(arreglo)
    izq, der = 0, len(a) - 1
    recorrido = []
    while izq <= der:
        medio = (izq + der) // 2
        recorrido.append({"izq": izq, "der": der, "medio": medio, "valor": a[medio]})
        if a[medio] == objetivo:
            return {"ordenado": a, "indice": medio, "encontrado": True, "recorrido": recorrido}
        if a[medio] < objetivo:
            izq = medio + 1
        else:
            der = medio - 1
    return {"ordenado": a, "indice": -1, "encontrado": False, "recorrido": recorrido}


def curva_s(avances):
    """Acumulado (curva S): avance físico mensual -> avance acumulado %."""
    acumulado, total = [], 0
    for x in avances:
        total += x
        acumulado.append(round(total, 2))
    return {"mensual": list(avances), "acumulado": acumulado, "total": round(total, 2)}


FUENTES = {
    "variables": calcular_concreto,
    "arrays": analizar_array,
    "burbuja": burbuja,
    "binaria": busqueda_binaria,
    "curva_s": curva_s,
}
