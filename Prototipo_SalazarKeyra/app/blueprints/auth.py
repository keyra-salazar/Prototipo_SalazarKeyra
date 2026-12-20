from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models import Usuario

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def inicio():
    rol = session.get('rol')
    if rol == 'ADMIN':
        return redirect(url_for('admin.dashboard'))
    elif rol == 'DOCENTE':
        return redirect(url_for('docente.dashboard'))
    elif rol == 'ESTUDIANTE':
        return redirect(url_for('estudiante.dashboard'))
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        correo = request.form.get('correo', '').strip().lower()
        password = request.form.get('password', '')
        usuario = Usuario.query.filter_by(correo=correo).first()
        if usuario and usuario.check_password(password):
            session['user_id'] = usuario.id_usuario
            session['correo'] = usuario.correo
            session['rol'] = usuario.rol
            flash('Inicio de sesión exitoso.', 'success')
            return redirect(url_for('auth.inicio'))
        flash('Credenciales incorrectas.', 'danger')
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada correctamente.', 'info')
    return redirect(url_for('auth.login'))
