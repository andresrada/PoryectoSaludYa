"""Acceso a SQLite y creación del esquema."""
import sqlite3
from pathlib import Path


class ClosingConnection(sqlite3.Connection):
    """Connection que también se cierra al salir del bloque with."""
    def __exit__(self, exc_type, exc_value, traceback):
        result = super().__exit__(exc_type, exc_value, traceback)
        self.close()
        return result


class Database:
    def __init__(self, path=None):
        self.path = path or str(Path(__file__).resolve().parent / 'citas_inclusivas.db')
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.path, factory=ClosingConnection)
        connection.row_factory = sqlite3.Row
        connection.execute('PRAGMA foreign_keys = ON')
        return connection

    def initialize(self):
        with self.connect() as con:
            con.executescript('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL, last_name TEXT NOT NULL,
                    doc_type TEXT NOT NULL, doc_number TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'patient' CHECK(role IN ('patient','admin')),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE TABLE IF NOT EXISTS appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    service TEXT NOT NULL, place TEXT NOT NULL,
                    appointment_date TEXT NOT NULL, appointment_time TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Pendiente'
                      CHECK(status IN ('Pendiente','Confirmada','Cancelada')),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                );
                CREATE INDEX IF NOT EXISTS idx_appointments_user ON appointments(user_id);
                CREATE INDEX IF NOT EXISTS idx_appointments_slot
                  ON appointments(place, appointment_date, appointment_time, status);
                CREATE UNIQUE INDEX IF NOT EXISTS uq_active_appointment_slot
                  ON appointments(place, appointment_date, appointment_time)
                  WHERE status IN ('Pendiente','Confirmada');
            ''')
