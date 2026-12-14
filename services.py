"""Reglas de negocio implementadas mediante clases orientadas a objetos."""
import re, os, hashlib, hmac, base64
from datetime import date, datetime

def generate_password_hash(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310000)
    return "pbkdf2_sha256$310000$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(digest).decode()

def check_password_hash(encoded, password):
    try:
        algorithm, rounds, salt_text, digest_text = encoded.split("$")
        if algorithm != "pbkdf2_sha256": return False
        salt = base64.b64decode(salt_text); expected = base64.b64decode(digest_text)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, int(rounds))
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


class AuthService:
    DOC_TYPES = {'Cédula de ciudadanía', 'Documento ficticio'}

    def __init__(self, database):
        self.db = database
        self._ensure_admin()

    def _ensure_admin(self):
        with self.db.connect() as con:
            exists = con.execute("SELECT id FROM users WHERE doc_number=?", ('admin-demo',)).fetchone()
            if not exists:
                con.execute('''INSERT INTO users(first_name,last_name,doc_type,doc_number,password_hash,role)
                               VALUES(?,?,?,?,?,?)''', ('Administrador', 'del sistema', 'Interno',
                               'admin-demo', generate_password_hash('1234'), 'admin'))

    @staticmethod
    def _clean(value):
        return re.sub(r'\s+', ' ', (value or '').strip())

    def register(self, first_name, last_name, doc_type, doc_number, password, confirm):
        first_name, last_name = self._clean(first_name), self._clean(last_name)
        doc_number = self._clean(doc_number)
        if not all([first_name, last_name, doc_type, doc_number, password, confirm]):
            raise ValueError('Completa todos los campos obligatorios.')
        if len(first_name) > 80 or len(last_name) > 80 or not re.fullmatch(r'[\w .-]{3,30}', doc_number):
            raise ValueError('Revisa nombres y número de documento (3 a 30 caracteres).')
        if doc_type not in self.DOC_TYPES:
            raise ValueError('Selecciona un tipo de documento válido.')
        if len(password) < 8:
            raise ValueError('La contraseña debe tener al menos 8 caracteres.')
        if password != confirm:
            raise ValueError('Las contraseñas no coinciden.')
        with self.db.connect() as con:
            if con.execute('SELECT id FROM users WHERE doc_number=?', (doc_number,)).fetchone():
                raise ValueError('Ya existe una cuenta con ese documento.')
            con.execute('''INSERT INTO users(first_name,last_name,doc_type,doc_number,password_hash,role)
                           VALUES(?,?,?,?,?,'patient')''',
                        (first_name, last_name, doc_type, doc_number, generate_password_hash(password)))

    def login(self, doc_number, password):
        with self.db.connect() as con:
            row = con.execute('SELECT * FROM users WHERE doc_number=?',
                              (self._clean(doc_number),)).fetchone()
        if row and check_password_hash(row['password_hash'], password or ''):
            return dict(row)
        return None

    def list_patients(self):
        with self.db.connect() as con:
            return [dict(r) for r in con.execute("SELECT id,first_name,last_name,doc_type,doc_number,created_at FROM users WHERE role='patient' ORDER BY id DESC")]


class AppointmentService:
    SERVICES = ('Medicina general', 'Odontología', 'Apoyo terapéutico')
    LOCATIONS = ('Bogotá · sector de Niza', 'Zipaquirá')
    TIMES = ('08:00', '10:30', '14:00')

    def __init__(self, database):
        self.db = database

    def create(self, user_id, service, place, appointment_date, appointment_time):
        if service not in self.SERVICES or place not in self.LOCATIONS or appointment_time not in self.TIMES:
            raise ValueError('Selecciona un servicio, sede y horario de la lista disponible.')
        try:
            chosen = datetime.strptime(appointment_date, '%Y-%m-%d').date()
        except (ValueError, TypeError):
            raise ValueError('La fecha no tiene un formato válido.')
        if chosen < date.today():
            raise ValueError('No puedes solicitar una cita en una fecha anterior a hoy.')
        with self.db.connect() as con:
            occupied = con.execute('''SELECT id FROM appointments WHERE place=? AND appointment_date=?
                AND appointment_time=? AND status IN ('Pendiente','Confirmada')''',
                (place, appointment_date, appointment_time)).fetchone()
            if occupied:
                raise ValueError('La franja seleccionada ya está ocupada. Elige otra.')
            con.execute('''INSERT INTO appointments(user_id,service,place,appointment_date,appointment_time)
                           VALUES(?,?,?,?,?)''', (user_id, service, place, appointment_date, appointment_time))

    def for_patient(self, user_id, status='all'):
        with self.db.connect() as con:
            if status not in {'all', 'Pendiente', 'Confirmada', 'Cancelada'}:
                status = 'all'
            query = 'SELECT * FROM appointments WHERE user_id=?'
            args = [user_id]
            if status != 'all':
                query += ' AND status=?'; args.append(status)
            query += ' ORDER BY appointment_date DESC, appointment_time DESC'
            return [dict(r) for r in con.execute(query, args)]

    def get_for_patient(self, appointment_id, user_id):
        with self.db.connect() as con:
            row = con.execute('SELECT * FROM appointments WHERE id=? AND user_id=?',
                              (appointment_id, user_id)).fetchone()
            return dict(row) if row else None

    def cancel(self, appointment_id, user_id):
        with self.db.connect() as con:
            row = con.execute('SELECT * FROM appointments WHERE id=? AND user_id=?',
                              (appointment_id, user_id)).fetchone()
            if not row or row['status'] == 'Cancelada' or row['appointment_date'] < date.today().isoformat():
                raise ValueError('No es posible cancelar esta solicitud.')
            con.execute("UPDATE appointments SET status='Cancelada' WHERE id=?", (appointment_id,))

    def all_for_admin(self):
        with self.db.connect() as con:
            return [dict(r) for r in con.execute('''SELECT a.*,u.first_name,u.last_name,u.doc_number
                FROM appointments a JOIN users u ON u.id=a.user_id ORDER BY a.created_at DESC''')]

    def set_status(self, appointment_id, status):
        if status not in {'Confirmada', 'Cancelada'}:
            raise ValueError('Estado no permitido.')
        with self.db.connect() as con:
            cur = con.execute("UPDATE appointments SET status=? WHERE id=? AND status='Pendiente'",
                              (status, appointment_id))
            if cur.rowcount != 1:
                raise ValueError('La solicitud no existe o ya fue gestionada.')
