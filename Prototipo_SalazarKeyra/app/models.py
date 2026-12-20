from datetime import datetime, date, timedelta
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Usuario(db.Model):
    __tablename__ = 'usuario'
    id_usuario = db.Column(db.Integer, primary_key=True)
    correo = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False)  # ADMIN | DOCENTE | ESTUDIANTE

    alumno = db.relationship('Alumno', backref='usuario', uselist=False, cascade='all, delete-orphan')
    docente = db.relationship('Docente', backref='usuario', uselist=False, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Alumno(db.Model):
    __tablename__ = 'alumno'
    id_alumno = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey('usuario.id_usuario'), unique=True, nullable=False)
    matricula = db.Column(db.String(30), unique=True, nullable=False)
    nombre_completo = db.Column(db.String(150), nullable=False)
    telefono = db.Column(db.String(20))

    inscripciones = db.relationship('Inscripcion', backref='alumno', lazy=True)

class Docente(db.Model):
    __tablename__ = 'docente'
    id_docente = db.Column(db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey('usuario.id_usuario'), unique=True, nullable=False)
    num_empleado = db.Column(db.String(30), unique=True, nullable=False)
    nombre_completo = db.Column(db.String(150), nullable=False)

    grupos = db.relationship('Grupo', backref='docente', lazy=True)

prerrequisito = db.Table(
    'prerrequisito',
    db.Column('id_materia', db.Integer, db.ForeignKey('materia.id_materia'), primary_key=True),
    db.Column('id_materia_req', db.Integer, db.ForeignKey('materia.id_materia'), primary_key=True)
)

class Materia(db.Model):
    __tablename__ = 'materia'
    id_materia = db.Column(db.Integer, primary_key=True)
    clave = db.Column(db.String(20), unique=True, nullable=False)
    nombre = db.Column(db.String(120), nullable=False)
    creditos = db.Column(db.Integer, nullable=False, default=6)

    prerrequisitos = db.relationship(
        'Materia',
        secondary=prerrequisito,
        primaryjoin=id_materia == prerrequisito.c.id_materia,
        secondaryjoin=id_materia == prerrequisito.c.id_materia_req,
        backref='es_requisito_de'
    )

class Grupo(db.Model):
    __tablename__ = 'grupo'
    id_grupo = db.Column(db.Integer, primary_key=True)
    id_materia = db.Column(db.Integer, db.ForeignKey('materia.id_materia'), nullable=False)
    id_docente = db.Column(db.Integer, db.ForeignKey('docente.id_docente'), nullable=False)
    periodo = db.Column(db.String(30), nullable=False)
    cupo_maximo = db.Column(db.Integer, nullable=False, default=35)
    # Fecha de fin de exámenes para validar RN-03 (cierre 5 días hábiles después)
    fecha_fin_examenes = db.Column(db.Date, nullable=True)

    materia = db.relationship('Materia', backref='grupos')
    inscripciones = db.relationship('Inscripcion', backref='grupo', lazy=True)

    def esta_cerrado_para_captura(self):
        """RN-03: Bloqueo automático 5 días hábiles después de concluir exámenes finales."""
        if not self.fecha_fin_examenes:
            return False
        dias_habiles = 0
        cursor = self.fecha_fin_examenes
        while dias_habiles < 5:
            cursor += timedelta(days=1)
            if cursor.weekday() < 5:  # lunes a viernes
                dias_habiles += 1
        return date.today() > cursor

class Inscripcion(db.Model):
    __tablename__ = 'inscripcion'
    id_inscripcion = db.Column(db.Integer, primary_key=True)
    id_alumno = db.Column(db.Integer, db.ForeignKey('alumno.id_alumno'), nullable=False)
    id_grupo = db.Column(db.Integer, db.ForeignKey('grupo.id_grupo'), nullable=False)
    fecha_inscripcion = db.Column(db.Date, nullable=False, default=date.today)

    asistencias = db.relationship('Asistencia', backref='inscripcion', lazy=True, cascade='all, delete-orphan')
    calificacion = db.relationship('Calificacion', backref='inscripcion', uselist=False, cascade='all, delete-orphan')

class Asistencia(db.Model):
    __tablename__ = 'asistencia'
    id_asistencia = db.Column(db.Integer, primary_key=True)
    id_inscripcion = db.Column(db.Integer, db.ForeignKey('inscripcion.id_inscripcion'), nullable=False)
    fecha = db.Column(db.Date, nullable=False, default=date.today)
    estado = db.Column(db.String(15), nullable=False, default='PRESENTE')  # PRESENTE | FALTA | RETARDO

class Calificacion(db.Model):
    __tablename__ = 'calificacion'
    id_calificacion = db.Column(db.Integer, primary_key=True)
    id_inscripcion = db.Column(db.Integer, db.ForeignKey('inscripcion.id_inscripcion'), unique=True, nullable=False)
    parcial_1 = db.Column(db.Float, nullable=True)
    parcial_2 = db.Column(db.Float, nullable=True)
    final = db.Column(db.Float, nullable=True)
    cerrada = db.Column(db.Boolean, nullable=False, default=False)

    auditorias = db.relationship('AuditoriaCalificacion', backref='calificacion', lazy=True, cascade='all, delete-orphan')

class AuditoriaCalificacion(db.Model):
    __tablename__ = 'auditoria_calificacion'
    id_auditoria = db.Column(db.Integer, primary_key=True)
    id_calificacion = db.Column(db.Integer, db.ForeignKey('calificacion.id_calificacion'), nullable=False)
    id_usuario = db.Column(db.Integer, db.ForeignKey('usuario.id_usuario'), nullable=False)
    valor_anterior = db.Column(db.Float, nullable=True)
    valor_nuevo = db.Column(db.Float, nullable=True)
    fecha_cambio = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    usuario = db.relationship('Usuario')
