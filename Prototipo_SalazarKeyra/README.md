# Sistema Integral de Control Escolar (SICE) — Prototipo Funcional

Prototipo web desarrollado en **Python + Flask (Blueprints) + SQLAlchemy + Bootstrap 5 + ReportLab**, siguiendo la arquitectura en tres capas del Proyecto Integrador.

## Requisitos incluidos
- **RF-01 / RF-08:** Alta de alumnos, matrícula automática y actualización de contacto.
- **RF-02 / RN-01 / RN-02:** Inscripción validando prerrequisitos aprobados y cupo máximo de 35 alumnos por grupo.
- **RF-03:** Creación de grupos y asignación docente.
- **RF-04 / RN-03:** Captura de calificaciones con bloqueo automático 5 días hábiles después de exámenes finales.
- **RF-05:** Registro diario de asistencia.
- **RF-06 / RF-07 / RF-10:** Consulta de historial, boleta oficial y listas/actas de grupo en PDF.
- **RF-09:** Control de acceso basado en roles (RBAC) con contraseñas cifradas (hash).
- **RF-11:** Auditoría de modificaciones en calificaciones (usuario, fecha, valor anterior y nuevo).

## Instalación y ejecución local
1. Crear y activar entorno virtual:
   - Windows: `python -m venv venv && venv\Scripts\activate`
   - Linux/macOS: `python3 -m venv venv && source venv/bin/activate`
2. Instalar dependencias:
   `pip install -r requirements.txt`
3. Ejecutar la aplicación (crea la BD SQLite y datos de prueba automáticamente):
   `python app.py`
4. Abrir en el navegador: `http://127.0.0.1:5000`

*(Opcional: para usar MySQL 8.4, copia `.env.example` a `.env`, importa `schema.sql` en MySQL y configura `DATABASE_URL`).*

## Cuentas de prueba (contraseña para todas: `123456`)
- **Administrador Escolar:** `admin@sice.edu.mx`
- **Docente:** `docente@sice.edu.mx`
- **Estudiante:** `alumno@sice.edu.mx`
