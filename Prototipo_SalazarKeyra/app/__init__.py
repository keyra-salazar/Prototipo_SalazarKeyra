import os
from datetime import date, timedelta
from flask import Flask
from dotenv import load_dotenv
from app.models import db, Usuario, Alumno, Docente, Materia, Grupo, Inscripcion, Calificacion

def create_app():
    load_dotenv()
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'sice-clave-secreta-local-2026')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///sice.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    from app.blueprints.auth import auth_bp
    from app.blueprints.admin import admin_bp
    from app.blueprints.docente import docente_bp
    from app.blueprints.estudiante import estudiante_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(docente_bp)
    app.register_blueprint(estudiante_bp)

    with app.app_context():
        db.create_all()
        seed_demo_data()

    return app

def seed_demo_data():
    if Usuario.query.first():
        return
    u_admin = Usuario(correo='admin@sice.edu.mx', rol='ADMIN')
    u_admin.set_password('123456')
    u_doc = Usuario(correo='docente@sice.edu.mx', rol='DOCENTE')
    u_doc.set_password('123456')
    u_alu = Usuario(correo='alumno@sice.edu.mx', rol='ESTUDIANTE')
    u_alu.set_password('123456')
    db.session.add_all([u_admin, u_doc, u_alu])
    db.session.flush()

    doc = Docente(id_usuario=u_doc.id_usuario, num_empleado='EMP-001', nombre_completo='Dr. Alfredo Escalante (Demo)')
    alu = Alumno(id_usuario=u_alu.id_usuario, matricula='SICE-2026-0001', nombre_completo='Estudiante Demo', telefono='6670000000')
    db.session.add_all([doc, alu])
    db.session.flush()

    m1 = Materia(clave='INF-101', nombre='Fundamentos de Programación', creditos=6)
    m2 = Materia(clave='INF-201', nombre='Estructuras de Datos', creditos=6)
    m2.prerrequisitos.append(m1)  # RN-01 demo
    db.session.add_all([m1, m2])
    db.session.flush()

    g1 = Grupo(id_materia=m1.id_materia, id_docente=doc.id_docente, periodo='2026-2', cupo_maximo=35, fecha_fin_examenes=date.today() + timedelta(days=5))
    g2 = Grupo(id_materia=m2.id_materia, id_docente=doc.id_docente, periodo='2026-2', cupo_maximo=35, fecha_fin_examenes=date.today() + timedelta(days=5))
    db.session.add_all([g1, g2])
    db.session.flush()

    ins = Inscripcion(id_alumno=alu.id_alumno, id_grupo=g1.id_grupo, fecha_inscripcion=date.today())
    db.session.add(ins)
    db.session.flush()
    db.session.add(Calificacion(id_inscripcion=ins.id_inscripcion, parcial_1=9.0, parcial_2=9.5, final=9.25))
    db.session.commit()
