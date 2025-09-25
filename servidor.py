from flask import Flask, request, jsonify, make_response
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import base64
from functools import wraps
from pathlib import Path

# Ruta del archivo SQLite
DB_PATH = Path("tareas.db")

app = Flask(__name__)

# ---------------------- Base de datos ----------------------
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------------------- Autenticación ----------------------
def parse_basic_auth(auth_header: str):
    try:
        if not auth_header or not auth_header.startswith("Basic "):
            return None, None
        token_b64 = auth_header.split(" ", 1)[1]
        decoded = base64.b64decode(token_b64).decode("utf-8")
        usuario, password = decoded.split(":", 1)
        return usuario, password
    except Exception:
        return None, None

def require_basic_auth(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        usuario, password = parse_basic_auth(request.headers.get("Authorization"))
        if not usuario or not password:
            return unauthorized_response()
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT id, password_hash FROM usuarios WHERE usuario = ?", (usuario,))
        row = cur.fetchone()
        conn.close()
        if not row or not check_password_hash(row["password_hash"], password):
            return unauthorized_response()
        request.usuario_id = row["id"]
        request.usuario_nombre = usuario
        return fn(*args, **kwargs)
    return wrapper

def unauthorized_response():
    resp = make_response(jsonify({"error": "Credenciales inválidas o ausentes"}), 401)
    resp.headers["WWW-Authenticate"] = "Basic realm='Acceso a tareas'"
    return resp

# ---------------------- Endpoints ----------------------
@app.post("/registro")
def registro():
    data = request.get_json(silent=True) or {}
    usuario = data.get("usuario")
    password = data.get("contraseña") or data.get("password")
    if not usuario or not password:
        return jsonify({"error": "Campos requeridos: usuario y contraseña"}), 400

    password_hash = generate_password_hash(password)
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO usuarios (usuario, password_hash) VALUES (?, ?)", (usuario, password_hash))
        conn.commit()
        conn.close()
        return jsonify({"mensaje": f"Usuario '{usuario}' registrado con éxito"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "El usuario ya existe"}), 409

@app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    usuario = data.get("usuario")
    password = data.get("contraseña") or data.get("password")

    if not (usuario and password):
        usuario, password = parse_basic_auth(request.headers.get("Authorization"))

    if not (usuario and password):
        return jsonify({"error": "Proveer usuario y contraseña"}), 400

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT password_hash FROM usuarios WHERE usuario = ?", (usuario,))
    row = cur.fetchone()
    conn.close()
    if not row or not check_password_hash(row["password_hash"], password):
        return jsonify({"error": "Credenciales inválidas"}), 401

    return jsonify({"mensaje": "Login exitoso", "usuario": usuario}), 200

@app.get("/tareas")
@require_basic_auth
def tareas():
    usuario = request.usuario_nombre
    html = f"""
    <!doctype html>
    <html lang='es'>
    <head><meta charset='utf-8'><title>Tareas</title></head>
    <body>
        <h1>Bienvenido/a, {usuario}</h1>
        <p>Este es tu sistema de gestión de tareas.</p>
    </body>
    </html>
    """
    resp = make_response(html, 200)
    resp.headers["Content-Type"] = "text/html; charset=utf-8"
    return resp

if __name__ == "__main__":
    app.run(debug=True)
