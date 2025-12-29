from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib
import os

app = Flask(__name__)
app.secret_key = ''

DATABASE = 'usuarios.db'

def crear_tabla():

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT,
            nombre TEXT
        )
    ''')

    # Insertar un usuario de ejemplo si no existe
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] == 0:
        password_hash = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute(
            "INSERT INTO usuarios (username, password, email, nombre) VALUES (?, ?, ?, ?)",
            ("admin", password_hash, "admin@example.com", "Administrador")
        )

    conn.commit()
    conn.close()

# Crear la tabla al inicio
crear_tabla()

# Ruta principal (home)
@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

# Ruta de login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # Encriptar la contraseña
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT username, nombre FROM usuarios WHERE username=? AND password=?",
            (username, password_hash)
        )

        usuario = cursor.fetchone()
        conn.close()

        if usuario:
            session['username'] = usuario[0]
            session['nombre'] = usuario[1]
            flash('¡Inicio de sesión exitoso!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuario o contraseña incorrectos', 'error')

    return render_template('login.html')

# Ruta de registro
@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'username' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        email = request.form['email']
        nombre = request.form['nombre']

        # Validaciones básicas
        if password != confirm_password:
            flash('Las contraseñas no coinciden', 'error')
            return redirect(url_for('register'))

        if len(password) < 6:
            flash('La contraseña debe tener al menos 6 caracteres', 'error')
            return redirect(url_for('register'))

        # Encriptar contraseña
        password_hash = hashlib.sha256(password.encode()).hexdigest()

        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO usuarios (username, password, email, nombre) VALUES (?, ?, ?, ?)",
                (username, password_hash, email, nombre)
            )

            conn.commit()
            conn.close()

            flash('¡Registro exitoso! Ahora puedes iniciar sesión', 'success')
            return redirect(url_for('login'))

        except sqlite3.IntegrityError:
            flash('El nombre de usuario ya existe', 'error')

    return render_template('register.html')

# Dashboard (solo accesible si hay sesión)
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))

    return render_template('dashboard.html',
                          nombre=session.get('nombre'),
                          username=session.get('username'))

# Cerrar sesión
@app.route('/logout')
def logout():
    session.clear()
    flash('Has cerrado sesión correctamente', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)