"""
Directorio de Contactos - Aplicación base para la Tarea 4 (Pruebas Automatizadas).
Flask + SQLite. Incluye login y CRUD completo de contactos.

Autor: Juan E. Reyes Morillo
"""
import os
import re
import sqlite3
from functools import wraps

from flask import (Flask, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("CONTACTOS_DB", os.path.join(BASE_DIR, "contactos.db"))

# Reglas de validación (se prueban en los casos de límites)
NOMBRE_MIN, NOMBRE_MAX = 2, 50
TELEFONO_MIN, TELEFONO_MAX = 7, 15
EMAIL_MAX = 100
USUARIO_MAX = 20
BUSQUEDA_MAX = 50
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "tarea4-p3-clave-de-desarrollo")


# ---------------------------------------------------------------- base de datos
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            clave TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS contactos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL,
            email TEXT NOT NULL
        );
        """
    )
    existe = db.execute("SELECT 1 FROM usuarios WHERE usuario = ?", ("admin",)).fetchone()
    if not existe:
        db.execute(
            "INSERT INTO usuarios (usuario, clave) VALUES (?, ?)",
            ("admin", generate_password_hash("Admin123")),
        )
    db.commit()
    db.close()


# ---------------------------------------------------------------- utilidades
def login_requerido(vista):
    @wraps(vista)
    def envoltura(*args, **kwargs):
        if "usuario" not in session:
            flash("Debe iniciar sesión para continuar.", "error")
            return redirect(url_for("login"))
        return vista(*args, **kwargs)
    return envoltura


def validar_contacto(nombre, telefono, email):
    errores = []
    if not nombre:
        errores.append("El nombre es obligatorio.")
    elif not (NOMBRE_MIN <= len(nombre) <= NOMBRE_MAX):
        errores.append(f"El nombre debe tener entre {NOMBRE_MIN} y {NOMBRE_MAX} caracteres.")
    if not telefono:
        errores.append("El teléfono es obligatorio.")
    elif not telefono.isdigit():
        errores.append("El teléfono solo puede contener números.")
    elif not (TELEFONO_MIN <= len(telefono) <= TELEFONO_MAX):
        errores.append(f"El teléfono debe tener entre {TELEFONO_MIN} y {TELEFONO_MAX} dígitos.")
    if not email:
        errores.append("El correo es obligatorio.")
    elif len(email) > EMAIL_MAX:
        errores.append(f"El correo no puede superar {EMAIL_MAX} caracteres.")
    elif not EMAIL_RE.match(email):
        errores.append("El correo no tiene un formato válido.")
    return errores


def leer_formulario():
    return (
        request.form.get("nombre", "").strip(),
        request.form.get("telefono", "").strip(),
        request.form.get("email", "").strip(),
    )


# ---------------------------------------------------------------- autenticación
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        clave = request.form.get("clave", "")
        if not usuario or not clave:
            flash("Usuario y contraseña son obligatorios.", "error")
        elif len(usuario) > USUARIO_MAX:
            flash(f"El usuario no puede superar {USUARIO_MAX} caracteres.", "error")
        else:
            fila = get_db().execute(
                "SELECT * FROM usuarios WHERE usuario = ?", (usuario,)
            ).fetchone()
            if fila and check_password_hash(fila["clave"], clave):
                session["usuario"] = usuario
                flash(f"Bienvenido, {usuario}.", "exito")
                return redirect(url_for("listar"))
            flash("Usuario o contraseña incorrectos.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "exito")
    return redirect(url_for("login"))


# ---------------------------------------------------------------- CRUD
@app.route("/contactos")
@login_requerido
def listar():
    q = request.args.get("q", "").strip()
    error = None
    if len(q) > BUSQUEDA_MAX:
        error = f"La búsqueda no puede superar {BUSQUEDA_MAX} caracteres."
        contactos = []
    elif q:
        contactos = get_db().execute(
            "SELECT * FROM contactos WHERE nombre LIKE ? ORDER BY nombre", (f"%{q}%",)
        ).fetchall()
    else:
        contactos = get_db().execute("SELECT * FROM contactos ORDER BY nombre").fetchall()
    return render_template("lista.html", contactos=contactos, q=q, error=error)


@app.route("/contactos/nuevo", methods=["GET", "POST"])
@login_requerido
def crear():
    datos = {"nombre": "", "telefono": "", "email": ""}
    if request.method == "POST":
        nombre, telefono, email = leer_formulario()
        datos = {"nombre": nombre, "telefono": telefono, "email": email}
        errores = validar_contacto(nombre, telefono, email)
        if not errores:
            db = get_db()
            db.execute(
                "INSERT INTO contactos (nombre, telefono, email) VALUES (?, ?, ?)",
                (nombre, telefono, email),
            )
            db.commit()
            flash("Contacto creado correctamente.", "exito")
            return redirect(url_for("listar"))
        for e in errores:
            flash(e, "error")
    return render_template("formulario.html", titulo="Nuevo contacto", datos=datos)


def obtener_contacto(cid):
    return get_db().execute("SELECT * FROM contactos WHERE id = ?", (cid,)).fetchone()


@app.route("/contactos/<int:cid>/editar", methods=["GET", "POST"])
@login_requerido
def editar(cid):
    contacto = obtener_contacto(cid)
    if contacto is None:
        flash("El contacto no existe.", "error")
        return redirect(url_for("listar"))
    datos = dict(contacto)
    if request.method == "POST":
        nombre, telefono, email = leer_formulario()
        datos.update(nombre=nombre, telefono=telefono, email=email)
        errores = validar_contacto(nombre, telefono, email)
        if not errores:
            db = get_db()
            db.execute(
                "UPDATE contactos SET nombre = ?, telefono = ?, email = ? WHERE id = ?",
                (nombre, telefono, email, cid),
            )
            db.commit()
            flash("Contacto actualizado correctamente.", "exito")
            return redirect(url_for("listar"))
        for e in errores:
            flash(e, "error")
    return render_template("formulario.html", titulo="Editar contacto", datos=datos)


@app.route("/contactos/<int:cid>/eliminar", methods=["GET", "POST"])
@login_requerido
def eliminar(cid):
    contacto = obtener_contacto(cid)
    if contacto is None:
        flash("El contacto no existe.", "error")
        return redirect(url_for("listar"))
    if request.method == "POST":
        if request.form.get("confirmar") == "si":
            db = get_db()
            db.execute("DELETE FROM contactos WHERE id = ?", (cid,))
            db.commit()
            flash("Contacto eliminado correctamente.", "exito")
        else:
            flash("Eliminación cancelada.", "info")
        return redirect(url_for("listar"))
    return render_template("eliminar.html", contacto=contacto)


init_db()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=False)
