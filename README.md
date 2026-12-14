# Citas Claras — A&G Servicios de Salud

Prototipo web académico que convierte el diseño de Canva de la Actividad 4 en una aplicación Python/Flask con base de datos local SQLite.

## Requisitos
- Python 3.10 o superior.
- pip.

## Instalación
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Windows CMD: .venv\Scripts\activate.bat
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Abrir `http://127.0.0.1:5000` en el navegador. SQLite crea automáticamente `citas_inclusivas.db` en la carpeta del proyecto.

## Accesos de demostración
- Administrador: documento `admin-demo`, contraseña `1234`.
- Paciente: crear una cuenta desde «Crear cuenta».

El administrador de demostración se crea al iniciar la aplicación. Cambia la contraseña y `SECRET_KEY` antes de cualquier despliegue.

## Funcionalidades
- Registro de pacientes con validación de campos, documento único, confirmación y hash de contraseña.
- Inicio y cierre de sesión con control de roles.
- Panel de inicio y resumen de citas del paciente.
- Solicitud de cita con validación de servicio, sede, fecha, horario y disponibilidad local.
- Consulta y filtro por estado, detalle y cancelación de solicitudes.
- Panel administrativo para confirmar o rechazar solicitudes y consultar usuarios.
- Información general, centro de ayuda con vista previa escrita y control de tamaño de texto.

## Estructura
- `app.py`: rutas, sesiones, control de acceso y presentación.
- `database.py`: conexión SQLite, tablas e índices.
- `models.py`: clases de dominio `User` y `Appointment`.
- `services.py`: reglas de negocio y validaciones (`AuthService`, `AppointmentService`).
- `templates/`: interfaces HTML.
- `static/`: estilos y JavaScript.

## Alcance y limitaciones
Los servicios, sedes y franjas se basan en el prototipo Canva. Los datos son de prueba; las solicitudes no se transmiten a A&G ni reservan agenda real. No hay historia clínica, diagnóstico, facturación, integración con EPS ni notificaciones institucionales. No ingresar datos personales o clínicos reales. El administrador y clave incluidos son solo para demostración.

## Repositorio Git
```bash
git init
git add .
git commit -m "Implementa prototipo inclusivo con Flask y SQLite"
git branch -M main
git remote add origin https://github.com/USUARIO/citas-inclusivas.git
git push -u origin main
```
No subir `citas_inclusivas.db`, `.venv`, claves reales ni datos personales. El archivo `.gitignore` los excluye.

## Documentación incluida para el repositorio
La carpeta `docs/` contiene el manual técnico PDF, los documentos base de las actividades 2 y 4 y el código original exportado desde Canva, como respaldo de trazabilidad del desarrollo.
