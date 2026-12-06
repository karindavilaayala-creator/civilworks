"""Controlador del panel principal de Civil Works Ultra Pro.

Todos los indicadores proceden de SQLite. No se fabrican importes ni
porcentajes: cuando una tabla no contiene ese dato, se muestra como pendiente.
"""
from datetime import date, datetime


def construir_dashboard(con, usuario_id, modulos):
    conteos = []
    for modulo in modulos:
        cantidad = con.execute(
            f"SELECT COUNT(*) FROM tbl_12_m{modulo['n']}_base"
        ).fetchone()[0]
        conteos.append((modulo, cantidad))

    total_registros = sum(cantidad for _, cantidad in conteos)
    tareas_prioridad = {
        fila["prioridad"]: fila["cantidad"]
        for fila in con.execute(
            """SELECT prioridad, COUNT(*) AS cantidad FROM tareas
               WHERE usuario_id=? AND estado!='done' GROUP BY prioridad""",
            (usuario_id,),
        )
    }
    tareas_estado = {
        fila["estado"]: fila["cantidad"]
        for fila in con.execute(
            "SELECT estado, COUNT(*) AS cantidad FROM tareas WHERE usuario_id=? GROUP BY estado",
            (usuario_id,),
        )
    }
    emisiones = con.execute(
        "SELECT * FROM tbl_12_m17_pdf_log ORDER BY id DESC LIMIT 5"
    ).fetchall()
    total_pdf = con.execute("SELECT COUNT(*) FROM tbl_12_m17_pdf_log").fetchone()[0]

    # Agenda próxima del usuario autenticado.
    hoy = date.today().isoformat()
    eventos = con.execute(
        """SELECT id,titulo,descripcion,fecha_limite,prioridad,estado,emoji
           FROM tareas WHERE usuario_id=? AND fecha_limite!='' AND fecha_limite>=?
           ORDER BY fecha_limite ASC, id DESC LIMIT 8""",
        (usuario_id, hoy),
    ).fetchall()
    eventos_mes = con.execute(
        """SELECT id,titulo,descripcion,fecha_limite,prioridad,estado,emoji
           FROM tareas WHERE usuario_id=? AND fecha_limite!='' ORDER BY fecha_limite""",
        (usuario_id,),
    ).fetchall()

    # Obras: se usa el catálogo real del módulo 02 y sus estatus.
    obras = con.execute(
        """SELECT COUNT(*) AS total,
           SUM(CASE WHEN lower(e.nombre) IN ('activo','en proceso') THEN 1 ELSE 0 END) AS activas,
           SUM(CASE WHEN lower(e.nombre)='completado' THEN 1 ELSE 0 END) AS finalizadas
           FROM tbl_12_m2_base b JOIN estatus e ON e.id=b.estatus_id"""
    ).fetchone()

    # Ranking basado únicamente en tareas realmente finalizadas.
    ranking = con.execute(
        """SELECT u.nombre,u.avatar,COUNT(t.id) AS completadas
           FROM usuarios u LEFT JOIN tareas t ON t.usuario_id=u.id AND t.estado='done'
           GROUP BY u.id,u.nombre,u.avatar
           HAVING COUNT(t.id)>0 ORDER BY completadas DESC,u.nombre ASC LIMIT 5"""
    ).fetchall()

    # El módulo financiero registra conceptos, no importes estructurados.
    # Mostramos el volumen de registros y enlazamos al módulo sin inventar S/.
    finanzas_registros = con.execute("SELECT COUNT(*) FROM tbl_12_m10_base").fetchone()[0]
    notificaciones = con.execute(
        """SELECT titulo,mensaje,emoji,created_at FROM notificaciones
           WHERE usuario_id=? AND leida=0 ORDER BY id DESC LIMIT 4""",
        (usuario_id,),
    ).fetchall()

    total_tareas = sum(tareas_estado.values())
    completadas = tareas_estado.get("done", 0)
    avance = round(completadas * 100 / total_tareas) if total_tareas else 0

    return {
        "conteos": conteos,
        "total": total_registros,
        "tareas": tareas_prioridad,
        "por_estado": tareas_estado,
        "emisiones": emisiones,
        "n_pdf": total_pdf,
        "maxc": max((cantidad for _, cantidad in conteos), default=0) or 1,
        "total_modulos": len(modulos),
        "fecha_panel": datetime.now().strftime("%d/%m/%Y"),
        "eventos": [dict(x) for x in eventos],
        "eventos_mes": [dict(x) for x in eventos_mes],
        "obras_activas": obras["activas"] or 0,
        "obras_finalizadas": obras["finalizadas"] or 0,
        "obras_total": obras["total"] or 0,
        "ranking": [dict(x) for x in ranking],
        "finanzas_registros": finanzas_registros,
        "notificaciones_panel": [dict(x) for x in notificaciones],
        "avance_tareas": avance,
        "total_tareas": total_tareas,
        "completadas": completadas,
        "fecha_iso": hoy,
    }
