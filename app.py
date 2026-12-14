"""Aplicación web académica de citas inclusivas para A&G Servicios de Salud."""
from datetime import date, datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from database import Database
from services import AuthService, AppointmentService

app = Flask(__name__)
app.config.update(SECRET_KEY='cambiar-esta-clave-en-produccion', SESSION_COOKIE_HTTPONLY=True,
                  SESSION_COOKIE_SAMESITE='Lax')
db = Database()
auth = AuthService(db)
appointments = AppointmentService(db)


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session:
            flash('Inicia sesión para continuar.', 'warning')
            return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapper


def role_required(role):
    def decorator(fn):
        @wraps(fn)
        @login_required
        def wrapper(*args, **kwargs):
            if session.get('role') != role:
                abort(403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


@app.context_processor
def common_values():
    return {'today': date.today().isoformat(), 'services': AppointmentService.SERVICES,
            'locations': AppointmentService.LOCATIONS}


@app.route('/')
def index():
    return redirect(url_for('dashboard') if 'user_id' in session else url_for('login'))


@app.route('/registro', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            auth.register(first_name=request.form.get('first_name', ''),
                          last_name=request.form.get('last_name', ''),
                          doc_type=request.form.get('doc_type', ''),
                          doc_number=request.form.get('doc_number', ''),
                          password=request.form.get('password', ''),
                          confirm=request.form.get('confirm', ''))
            flash('Cuenta creada. Ya puedes iniciar sesión.', 'success')
            return redirect(url_for('login'))
        except ValueError as exc:
            flash(str(exc), 'danger')
    return render_template('register.html')


@app.route('/ingreso', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = auth.login(request.form.get('doc_number', ''), request.form.get('password', ''))
        if user:
            session.clear()
            session.update(user_id=user['id'], name=f"{user['first_name']} {user['last_name']}", role=user['role'])
            flash('Bienvenido/a. Has iniciado sesión correctamente.', 'success')
            return redirect(url_for('dashboard'))
        flash('Documento o contraseña incorrectos.', 'danger')
    return render_template('login.html')


@app.route('/salir')
def logout():
    session.clear()
    flash('Sesión cerrada.', 'info')
    return redirect(url_for('login'))


@app.route('/inicio')
@login_required
def dashboard():
    if session['role'] == 'admin':
        return redirect(url_for('admin_panel'))
    items = appointments.for_patient(session['user_id'])
    return render_template('dashboard.html', items=items,
                           pending=sum(x['status'] == 'Pendiente' for x in items),
                           confirmed=sum(x['status'] == 'Confirmada' for x in items))


@app.route('/solicitar-cita', methods=['GET', 'POST'])
@role_required('patient')
def request_appointment():
    if request.method == 'POST':
        try:
            appointments.create(session['user_id'], request.form.get('service', ''),
                                request.form.get('place', ''), request.form.get('date', ''),
                                request.form.get('time', ''))
            flash('Solicitud registrada con estado Pendiente. No representa una reserva institucional.', 'success')
            return redirect(url_for('my_appointments'))
        except ValueError as exc:
            flash(str(exc), 'danger')
    return render_template('request.html')


@app.route('/mis-citas')
@role_required('patient')
def my_appointments():
    items = appointments.for_patient(session['user_id'], request.args.get('status', 'all'))
    return render_template('appointments.html', items=items, selected=request.args.get('status', 'all'))


@app.route('/cita/<int:appointment_id>')
@role_required('patient')
def appointment_detail(appointment_id):
    item = appointments.get_for_patient(appointment_id, session['user_id'])
    if not item:
        abort(404)
    return render_template('detail.html', item=item)


@app.route('/cita/<int:appointment_id>/cancelar', methods=['POST'])
@role_required('patient')
def cancel_appointment(appointment_id):
    try:
        appointments.cancel(appointment_id, session['user_id'])
        flash('La solicitud fue cancelada.', 'success')
    except ValueError as exc:
        flash(str(exc), 'danger')
    return redirect(url_for('my_appointments'))


@app.route('/informacion')
@login_required
def information():
    return render_template('information.html')


@app.route('/ayuda', methods=['GET', 'POST'])
@role_required('patient')
def help_center():
    preview = None
    if request.method == 'POST':
        preview = request.form.get('message', '').strip()[:300]
        if not preview:
            flash('Escribe un mensaje para generar la vista previa.', 'warning')
    return render_template('help.html', preview=preview)


@app.route('/administracion')
@role_required('admin')
def admin_panel():
    return render_template('admin.html', items=appointments.all_for_admin(),
                           users=auth.list_patients())


@app.route('/administracion/cita/<int:appointment_id>/<action>', methods=['POST'])
@role_required('admin')
def admin_update(appointment_id, action):
    try:
        if action == 'confirmar':
            appointments.set_status(appointment_id, 'Confirmada')
        elif action == 'rechazar':
            appointments.set_status(appointment_id, 'Cancelada')
        else:
            abort(404)
        flash('Estado de la solicitud actualizado.', 'success')
    except ValueError as exc:
        flash(str(exc), 'danger')
    return redirect(url_for('admin_panel'))


@app.errorhandler(403)
def forbidden(_):
    return render_template('error.html', code=403, message='No tienes permisos para acceder a este módulo.'), 403


@app.errorhandler(404)
def not_found(_):
    return render_template('error.html', code=404, message='No se encontró el recurso solicitado.'), 404


if __name__ == '__main__':
    app.run(debug=True)
