"""Clases de dominio del sistema."""
from dataclasses import dataclass


@dataclass
class User:
    id: int
    first_name: str
    last_name: str
    doc_type: str
    doc_number: str
    role: str


@dataclass
class Appointment:
    id: int
    user_id: int
    service: str
    place: str
    appointment_date: str
    appointment_time: str
    status: str
