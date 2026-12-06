"""Civil Works ERP & BIM Integration Platform  -  Sistema 12
Proyecto final de Flask · Sector Construcción e Ingeniería Civil

Ejecutar:  python app.py   ->  http://127.0.0.1:5000
"""
import csv
import hashlib
import inspect
import io
import os
import secrets
import uuid
import sqlite3
from functools import wraps

from flask import (Flask, Response, abort, flash, g, jsonify, redirect, render_template, request,
                   send_file, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

import algoritmos
import database as dbm
import reports
from controllers.dashboard_controller import construir_dashboard
from importlib import import_module

app = Flask(__name__)


def _secret():
    path = os.path.join(dbm.BASE_DIR, "instance", "secret.key")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w") as f:
            f.write(secrets.token_hex(32))
    return open(path).read().strip()


app.secret_key = os.environ.get("SECRET_KEY") or _secret()
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
dbm.init_db()


# ------------------------------------------------------------- utilidades
def db():
    if "db" not in g:
        g.db = dbm.get_conn()
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    con = g.pop("db", None)
    if con is not None:
        con.close()


def current_user():
    uid = session.get("uid")
    if not uid:
        return None
    return db().execute("SELECT * FROM usuarios WHERE id=?", (uid,)).fetchone()


def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        g.user = current_user()
        if g.user is None:
            session.clear()
            flash("Inicia sesión para continuar 🔐", "info")
            return redirect(url_for("login", next=request.path))
        return f(*a, **kw)
    return wrapper


def notify(uid, titulo, mensaje="", emoji="🔔"):
    db().execute("INSERT INTO notificaciones(usuario_id,titulo,mensaje,emoji) VALUES (?,?,?,?)",
                 (uid, titulo, mensaje, emoji))
    db().commit()


def mod_or_404(n):
    if n not in dbm.MOD_BY_N:
        abort(404)
    return dbm.MOD_BY_N[n]


@app.context_processor
def inject():
    u = getattr(g, "user", None) or (current_user() if session.get("uid") else None)
    nc = 0
    if u:
        nc = db().execute("SELECT COUNT(*) FROM notificaciones WHERE usuario_id=? AND leida=0", (u["id"],)).fetchone()[0]
    return dict(user=u, notif_count=nc, MODULOS=dbm.MODULOS)


# ----------------------------------------------------------------- portada
@app.route("/")
def portada():
    return render_template("portada.html")


# ---------------------------------------------------------------- sesión
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        pw = request.form.get("password", "")
        u = db().execute("SELECT * FROM usuarios WHERE lower(email)=?", (email,)).fetchone()
        if u and check_password_hash(u["password_hash"], pw):
            session.clear()
            session["uid"] = u["id"]
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("dashboard"))
        flash("Correo o contraseña incorrectos 💔", "error")
    return render_template("login.html", modo="login")


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        email = request.form.get("email", "").strip().lower()
        pw = request.form.get("password", "")
        if len(nombre) < 2 or "@" not in email or len(pw) < 6:
            flash("Completa nombre, correo válido y contraseña de 6+ caracteres.", "error")
        else:
            try:
                cur = db().execute("INSERT INTO usuarios(nombre,email,password_hash) VALUES (?,?,?)",
                                   (nombre, email, generate_password_hash(pw)))
                db().commit()
                session.clear()
                session["uid"] = cur.lastrowid
                notify(cur.lastrowid, "¡Bienvenida a Civil Works!", "Tu cuenta fue creada con éxito.", "🌸")
                return redirect(url_for("dashboard"))
            except sqlite3.IntegrityError:
                flash("Ese correo ya está registrado.", "error")
    return render_template("login.html", modo="registro")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada. ¡Hasta pronto! 👋", "info")
    return redirect(url_for("portada"))


# --------------------------------------------------------------- dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    contexto = construir_dashboard(db(), g.user["id"], dbm.MODULOS)
    return render_template("dashboard.html", **contexto)


@app.route("/modulos")
@login_required
def modulos():
    conteos = [(m, db().execute(f"SELECT COUNT(*) FROM tbl_12_m{m['n']}_base").fetchone()[0]) for m in dbm.MODULOS]
    return render_template("modulos.html", conteos=conteos)


# ------------------------------------------------------- módulos (CRUD x20)
@app.route("/modulo/<int:n>")
@login_required
def modulo(n):
    m = mod_or_404(n)
    q = request.args.get("q", "").strip()
    controller_cls = getattr(import_module(f"controllers.module_{n:02d}_controller"), f"Module{n:02d}Controller")
    template, context = controller_cls().present(db(), m, q, request.args.get("tab", "registros"))
    return render_template(template, **context)


@app.post("/modulo/<int:n>/base/guardar")
@login_required
def base_guardar(n):
    m = mod_or_404(n)
    rid = request.form.get("id", "").strip()
    codigo = request.form.get("codigo", "").strip().upper()
    desc = request.form.get("descripcion", "").strip()
    est = request.form.get("estatus_id", "1")
    if not desc:
        flash("La descripción es obligatoria.", "error")
        return redirect(url_for("modulo", n=n))
    try:
        if rid:
            db().execute(f"UPDATE tbl_12_m{n}_base SET codigo=?, descripcion=?, estatus_id=? WHERE id=?",
                         (codigo, desc, est, rid))
            flash("Registro actualizado ✏️", "ok")
        else:
            if not codigo:
                nxt = db().execute(f"SELECT COALESCE(MAX(id),0)+1 FROM tbl_12_m{n}_base").fetchone()[0]
                codigo = f"{m['prefijo']}-{nxt:03d}"
            db().execute(f"INSERT INTO tbl_12_m{n}_base(codigo,descripcion,estatus_id) VALUES (?,?,?)", (codigo, desc, est))
            notify(g.user["id"], f"Nuevo registro en Módulo {n}", f"{codigo}: {desc[:60]}", m["emoji"])
            flash("Registro creado 💖", "ok")
        db().commit()
    except sqlite3.IntegrityError:
        flash("Ya existe un registro con ese código.", "error")
    return redirect(url_for("modulo", n=n))


@app.post("/modulo/<int:n>/base/<int:rid>/eliminar")
@login_required
def base_eliminar(n, rid):
    mod_or_404(n)
    db().execute(f"DELETE FROM tbl_12_m{n}_base WHERE id=?", (rid,))
    db().commit()
    flash("Registro eliminado 🗑️", "ok")
    return redirect(url_for("modulo", n=n))


@app.post("/modulo/<int:n>/config/guardar")
@login_required
def config_guardar(n):
    mod_or_404(n)
    cid = request.form.get("id", "")
    valor = request.form.get("valor", "").strip()
    if cid:
        db().execute(f"UPDATE tbl_12_m{n}_config SET valor=?, version=version+1 WHERE id=?", (valor, cid))
        flash("Parámetro guardado (nueva versión) ⚙️", "ok")
    else:
        p = request.form.get("parametro", "").strip()
        if p:
            db().execute(f"INSERT INTO tbl_12_m{n}_config(parametro,valor) VALUES (?,?)", (p, valor))
            flash("Parámetro agregado ⚙️", "ok")
    db().commit()
    return redirect(url_for("modulo", n=n, tab="config"))


@app.post("/modulo/<int:n>/config/<int:cid>/eliminar")
@login_required
def config_eliminar(n, cid):
    mod_or_404(n)
    db().execute(f"DELETE FROM tbl_12_m{n}_config WHERE id=?", (cid,))
    db().commit()
    return redirect(url_for("modulo", n=n, tab="config"))


@app.post("/modulo/<int:n>/rel/nuevo")
@login_required
def rel_nuevo(n):
    mod_or_404(n)
    try:
        db().execute(f"INSERT INTO rel_12_m{n}_entidad(m{n}_id,usuario_id,estado) VALUES (?,?,?)",
                     (int(request.form["base_id"]), int(request.form["usuario_id"]), request.form.get("estado", "Activo")))
        db().commit()
        flash("Asignación creada 🤝", "ok")
    except (KeyError, ValueError, sqlite3.IntegrityError):
        flash("No se pudo crear la asignación.", "error")
    return redirect(url_for("modulo", n=n, tab="rel"))


@app.post("/modulo/<int:n>/rel/<int:rid>/<accion>")
@login_required
def rel_accion(n, rid, accion):
    mod_or_404(n)
    if accion == "toggle":
        db().execute(f"UPDATE rel_12_m{n}_entidad SET estado=CASE estado WHEN 'Activo' THEN 'Inactivo' ELSE 'Activo' END WHERE id=?", (rid,))
    elif accion == "eliminar":
        db().execute(f"DELETE FROM rel_12_m{n}_entidad WHERE id=?", (rid,))
    else:
        abort(404)
    db().commit()
    return redirect(url_for("modulo", n=n, tab="rel"))


@app.route("/modulo/<int:n>/export.csv")
@login_required
def modulo_csv(n):
    mod_or_404(n)
    rows = db().execute(f"""SELECT b.id,b.codigo,b.descripcion,e.nombre AS estatus,b.created_at
                            FROM tbl_12_m{n}_base b JOIN estatus e ON e.id=b.estatus_id ORDER BY b.id""").fetchall()
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["id", "codigo", "descripcion", "estatus", "created_at"])
    w.writerows([tuple(r) for r in rows])
    return Response("﻿" + out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=modulo_{n}.csv"})


# ------------------------------------------- impresión térmica y QR (M18/M19)
def qr_matrix(texto):
    from reportlab.graphics.barcode import qrencoder
    q = qrencoder.QRCode(None, qrencoder.QRErrorCorrectLevel.M)
    q.addData(texto)
    q.make()
    n = q.getModuleCount()
    return [[q.isDark(r, c) for c in range(n)] for r in range(n)]


def _registro(n, rid):
    mod_or_404(n)
    r = db().execute(f"""SELECT b.*, e.nombre AS estatus FROM tbl_12_m{n}_base b
                         JOIN estatus e ON e.id=b.estatus_id WHERE b.id=?""", (rid,)).fetchone()
    if not r:
        abort(404)
    sha = hashlib.sha256(f"{n}|{r['codigo']}|{r['descripcion']}|{r['created_at']}".encode()).hexdigest()
    return r, sha


@app.route("/modulo/<int:n>/voucher/<int:rid>")
@login_required
def voucher(n, rid):
    r, sha = _registro(n, rid)
    return render_template("voucher.html", m=dbm.MOD_BY_N[n], r=r, sha=sha,
                           qr=qr_matrix(request.host_url + "verificar/" + sha))


@app.route("/modulo/<int:n>/escpos/<int:rid>.bin")
@login_required
def escpos(n, rid):
    """Genera bytes ESC/POS reales listos para enviar a una impresora térmica de 80 mm."""
    r, sha = _registro(n, rid)
    m = dbm.MOD_BY_N[n]
    enc = lambda s: s.encode("cp850", errors="replace")  # noqa: E731
    b = b"\x1b@" + b"\x1ba\x01" + b"\x1b!\x38" + enc("CIVILWORKS ERP\n") + b"\x1b!\x00"
    b += enc("Sistema 12 - Ingenieria Civil\n") + enc("-" * 42 + "\n") + b"\x1ba\x00"
    b += enc(f"Modulo {n}: {m['nombre'][:30]}\n") + enc(f"Codigo : {r['codigo']}\n")
    b += enc(f"Detalle: {r['descripcion'][:34]}\n") + enc(f"Estado : {r['estatus']}\n")
    b += enc(f"Fecha  : {r['created_at']}\n") + enc("-" * 42 + "\n")
    b += b"\x1ba\x01" + enc("SHA-256\n" + sha[:32] + "\n" + sha[32:] + "\n\n") + b"\n\n\n" + b"\x1dVB\x00"
    return Response(b, mimetype="application/octet-stream",
                    headers={"Content-Disposition": f"attachment; filename=ticket_m{n}_{r['codigo']}.bin"})


@app.route("/verificar/<hash>")
def verificar(hash):
    """Validación criptográfica pública (destino del QR de los PDF)."""
    hash = hash.lower()
    log = db().execute("""SELECT l.*, u.nombre FROM tbl_12_m17_pdf_log l LEFT JOIN usuarios u ON u.id=l.usuario_id
                          WHERE l.hash_sha256=?""", (hash,)).fetchone()
    return render_template("verificar.html", log=log, hash=hash)


# ----------------------------------------------------------------- reportes
@app.route("/reportes")
@login_required
def reportes():
    log = db().execute("""SELECT l.*, u.nombre FROM tbl_12_m17_pdf_log l LEFT JOIN usuarios u ON u.id=l.usuario_id
                          ORDER BY l.id DESC LIMIT 12""").fetchall()
    return render_template("reportes.html", REPORTES=reports.REPORTES, log=log)


@app.route("/reporte/<int:n>.pdf")
@login_required
def reporte(n):
    if n not in reports.REPORTES:
        abort(404)
    pdf, sha = reports.build(db(), n, g.user, request.host_url)
    notify(g.user["id"], f"Reporte {n} generado", f"{reports.REPORTES[n][0]} · SHA {sha[:12]}…", "📄")
    return send_file(io.BytesIO(pdf), mimetype="application/pdf", download_name=f"reporte_{n:02d}.pdf",
                     as_attachment=request.args.get("dl") == "1")


# --------------------------------------------------------------- calendario
@app.route("/calendario")
@login_required
def calendario():
    rows = db().execute("SELECT id,titulo,descripcion,fecha_limite,prioridad,estado,emoji FROM tareas WHERE usuario_id=? AND fecha_limite!='' ORDER BY fecha_limite", (g.user["id"],)).fetchall()
    return render_template("calendario.html", eventos=[dict(r) for r in rows])


# ------------------------------------------------------------------- tareas
def _t(row):
    return dict(row)


@app.route("/tareas")
@login_required
def tareas():
    rows = db().execute("SELECT * FROM tareas WHERE usuario_id=? ORDER BY id DESC", (g.user["id"],)).fetchall()
    return render_template("tareas.html", tareas=[_t(r) for r in rows])


def _validar_tarea(d):
    titulo = (d.get("titulo") or "").strip()
    if not titulo:
        return None
    pr = d.get("prioridad") if d.get("prioridad") in ("alta", "media", "baja") else "media"
    est = d.get("estado") if d.get("estado") in ("backlog", "todo", "doing", "done") else "backlog"
    col = d.get("color") or "#ff4fa3"
    if not (len(col) == 7 and col.startswith("#")):
        col = "#ff4fa3"
    return (titulo[:120], (d.get("descripcion") or "")[:400], pr, col, (d.get("emoji") or "🏗️")[:8], est,
            (d.get("fecha_limite") or "")[:10])


@app.post("/api/tareas")
@login_required
def api_tarea_crear():
    v = _validar_tarea(request.get_json(silent=True) or {})
    if not v:
        return jsonify(error="El título es obligatorio"), 400
    cur = db().execute("""INSERT INTO tareas(usuario_id,titulo,descripcion,prioridad,color,emoji,estado,fecha_limite)
                          VALUES (?,?,?,?,?,?,?,?)""", (g.user["id"],) + v)
    db().commit()
    return jsonify(_t(db().execute("SELECT * FROM tareas WHERE id=?", (cur.lastrowid,)).fetchone())), 201


@app.route("/api/tareas/<int:tid>", methods=["PUT", "DELETE"])
@login_required
def api_tarea(tid):
    row = db().execute("SELECT * FROM tareas WHERE id=? AND usuario_id=?", (tid, g.user["id"])).fetchone()
    if not row:
        abort(404)
    if request.method == "DELETE":
        db().execute("DELETE FROM tareas WHERE id=?", (tid,))
        db().commit()
        return jsonify(ok=True)
    d = request.get_json(silent=True) or {}
    merged = {**dict(row), **{k: v for k, v in d.items() if v is not None}}
    v = _validar_tarea(merged)
    if not v:
        return jsonify(error="El título es obligatorio"), 400
    db().execute("""UPDATE tareas SET titulo=?,descripcion=?,prioridad=?,color=?,emoji=?,estado=?,fecha_limite=? WHERE id=?""",
                 v + (tid,))
    db().commit()
    if v[5] == "done" and row["estado"] != "done":
        notify(g.user["id"], "¡Tarea completada! 🎉", v[0], "✅")
    return jsonify(_t(db().execute("SELECT * FROM tareas WHERE id=?", (tid,)).fetchone()))


# ----------------------------------------------------------- notificaciones
@app.route("/notificaciones")
@login_required
def notificaciones():
    rows = db().execute("SELECT * FROM notificaciones WHERE usuario_id=? ORDER BY id DESC", (g.user["id"],)).fetchall()
    return render_template("notificaciones.html", notifs=rows)


@app.get("/api/notificaciones")
@login_required
def api_notifs():
    rows = db().execute("SELECT * FROM notificaciones WHERE usuario_id=? ORDER BY id DESC LIMIT 6", (g.user["id"],)).fetchall()
    c = db().execute("SELECT COUNT(*) FROM notificaciones WHERE usuario_id=? AND leida=0", (g.user["id"],)).fetchone()[0]
    return jsonify(count=c, items=[dict(r) for r in rows])


@app.post("/api/notificaciones/leer-todas")
@login_required
def api_notifs_leer_todas():
    db().execute("UPDATE notificaciones SET leida=1 WHERE usuario_id=?", (g.user["id"],))
    db().commit()
    return jsonify(ok=True)


@app.post("/api/notificaciones/<int:nid>/leer")
@login_required
def api_notif_leer(nid):
    db().execute("UPDATE notificaciones SET leida=1 WHERE id=? AND usuario_id=?", (nid, g.user["id"]))
    db().commit()
    return jsonify(ok=True)


@app.delete("/api/notificaciones/<int:nid>")
@login_required
def api_notif_borrar(nid):
    db().execute("DELETE FROM notificaciones WHERE id=? AND usuario_id=?", (nid, g.user["id"]))
    db().commit()
    return jsonify(ok=True)


# ------------------------------------------------------------------- perfil
AVATARES = ["👷‍♀️", "👷", "👩‍💼", "👨‍💼", "👩‍🔧", "👨‍🔧", "👩‍🔬", "🦸‍♀️", "🧚‍♀️", "🦄", "🌸", "🐱"]


@app.route("/perfil", methods=["GET", "POST"])
@login_required
def perfil():
    if request.method == "POST":
        form = request.form.get("form")
        if form == "datos":
            nombre = request.form.get("nombre", "").strip()
            if len(nombre) < 2:
                flash("El nombre es muy corto.", "error")
            else:
                col = request.form.get("color", "#ff4fa3")
                col = col if len(col) == 7 and col.startswith("#") else "#ff4fa3"
                foto_actual = g.user["foto"] if "foto" in g.user.keys() else ""
                archivo = request.files.get("foto")
                if archivo and archivo.filename:
                    ext = os.path.splitext(secure_filename(archivo.filename))[1].lower()
                    if ext not in (".png", ".jpg", ".jpeg", ".webp"):
                        flash("La foto debe ser PNG, JPG o WEBP.", "error")
                        return redirect(url_for("perfil"))
                    contenido = archivo.read()
                    if len(contenido) > 4 * 1024 * 1024:
                        flash("La imagen supera el límite de 4 MB.", "error")
                        return redirect(url_for("perfil"))
                    upload_dir = os.path.join(app.static_folder, "uploads", "profiles")
                    os.makedirs(upload_dir, exist_ok=True)
                    nombre_archivo = f"user_{g.user['id']}_{uuid.uuid4().hex[:10]}{ext}"
                    destino = os.path.join(upload_dir, nombre_archivo)
                    with open(destino, "wb") as foto_out:
                        foto_out.write(contenido)
                    if foto_actual:
                        anterior = os.path.join(app.static_folder, foto_actual.replace("static/", "", 1))
                        if os.path.isfile(anterior):
                            try: os.remove(anterior)
                            except OSError: pass
                    foto_actual = f"uploads/profiles/{nombre_archivo}"
                db().execute("UPDATE usuarios SET nombre=?, rol=?, bio=?, avatar=?, color=?, foto=? WHERE id=?",
                             (nombre, request.form.get("rol", "Ingeniero")[:60], request.form.get("bio", "")[:240],
                              request.form.get("avatar", "👷")[:12], col, foto_actual, g.user["id"]))
                db().commit()
                flash("Perfil actualizado con éxito ✨", "ok")
        elif form == "clave":
            if not check_password_hash(g.user["password_hash"], request.form.get("actual", "")):
                flash("La contraseña actual no coincide.", "error")
            elif len(request.form.get("nueva", "")) < 6:
                flash("La nueva contraseña necesita 6+ caracteres.", "error")
            else:
                db().execute("UPDATE usuarios SET password_hash=? WHERE id=?",
                             (generate_password_hash(request.form["nueva"]), g.user["id"]))
                db().commit()
                notify(g.user["id"], "Contraseña actualizada", "Tu clave fue cambiada correctamente.", "🔐")
                flash("Contraseña cambiada 🔐", "ok")
        return redirect(url_for("perfil"))
    uid = g.user["id"]
    stats = dict(
        tareas=db().execute("SELECT COUNT(*) FROM tareas WHERE usuario_id=?", (uid,)).fetchone()[0],
        hechas=db().execute("SELECT COUNT(*) FROM tareas WHERE usuario_id=? AND estado='done'", (uid,)).fetchone()[0],
        reportes=db().execute("SELECT COUNT(*) FROM tbl_12_m17_pdf_log WHERE usuario_id=?", (uid,)).fetchone()[0],
        asign=sum(db().execute(f"SELECT COUNT(*) FROM rel_12_m{n}_entidad WHERE usuario_id=?", (uid,)).fetchone()[0] for n in range(1, 21)),
    )
    return render_template("perfil.html", stats=stats, AVATARES=AVATARES)


# -------------------------------------------------------------- fundamentos
@app.route("/fundamentos")
@login_required
def fundamentos():
    fuentes = {k: inspect.getsource(f) for k, f in algoritmos.FUENTES.items()}
    return render_template("fundamentos.html", fuentes=fuentes)


def _nums(txt, cast=float):
    return [cast(x) for x in str(txt).replace(";", ",").split(",") if x.strip()][:40]


@app.post("/api/algoritmo/<nombre>")
@login_required
def api_algoritmo(nombre):
    d = request.get_json(silent=True) or {}
    try:
        if nombre == "variables":
            r = algoritmos.calcular_concreto(float(d["largo"]), float(d["ancho"]), float(d["espesor"]), float(d["precio"]))
        elif nombre == "arrays":
            vals = _nums(d["valores"])
            if not vals:
                raise ValueError
            r = algoritmos.analizar_array(vals)
        elif nombre == "burbuja":
            r = algoritmos.burbuja(_nums(d["valores"]))
        elif nombre == "binaria":
            r = algoritmos.busqueda_binaria(_nums(d["valores"]), float(d["objetivo"]))
        elif nombre == "curva_s":
            r = algoritmos.curva_s(_nums(d["valores"]))
        else:
            abort(404)
    except (KeyError, ValueError, ZeroDivisionError):
        return jsonify(error="Revisa los datos: usa números separados por coma."), 400
    return jsonify(r)


@app.errorhandler(404)
def nf(_e):
    return render_template("error.html", code=404, msg="Esta zona de la obra no existe 🚧"), 404


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
