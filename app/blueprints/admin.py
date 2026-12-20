from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models import db, Usuario, Alumno, Docente, Materia, Grupo, Inscripcion, Calificacion, AuditoriaCalificacion
from app.decorators import role_required

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
@role_required('ADMIN')
def dashboard():
    stats = {
        'alumnos': Alumno.query.count(),
        'docentes': Docente.query.count(),
        'materias': Materia.query.count(),
        'grupos': Grupo.query.count(),
        'inscripciones': Inscripcion.query.count()
    }
    return render_template('admin/dashboard.html', stats=stats)

# RF-01 & RF-08: Alumnos
@admin_bp.route('/alumnos', methods=['GET', 'POST'])
@role_required('ADMIN')
def alumnos():
    if request.method == 'POST':
        nombre = request.form.get('nombre_completo', '').strip()
        correo = request.form.get('correo', '').strip().lower()
        telefono = request.form.get('telefono', '').strip()
        password = request.form.get('password', '123456')

        if not nombre or not correo:
            flash('Nombre y correo son obligatorios.', 'danger')
            return redirect(url_for('admin.alumnos'))
        if Usuario.query.filter_by(correo=correo).first():
            flash('Ya existe un usuario con ese correo.', 'danger')
            return redirect(url_for('admin.alumnos'))

        count = Alumno.query.count() + 1
        matricula = f"SICE-{date.today().year}-{count:04d}"

        u = Usuario(correo=correo, rol='ESTUDIANTE')
        u.set_password(password)
        db.session.add(u)
        db.session.flush()

        a = Alumno(id_usuario=u.id_usuario, matricula=matricula, nombre_completo=nombre, telefono=telefono)
        db.session.add(a)
        db.session.commit()
        flash(f'Alumno registrado con matrícula {matricula}.', 'success')
        return redirect(url_for('admin.alumnos'))

    lista = Alumno.query.order_by(Alumno.id_alumno.desc()).all()
    return render_template('admin/alumnos.html', alumnos=lista)

@admin_bp.route('/alumnos/<int:id_alumno>/contacto', methods=['POST'])
@role_required('ADMIN')
def actualizar_contacto(id_alumno):
    a = Alumno.query.get_or_404(id_alumno)
    a.telefono = request.form.get('telefono', '').strip()
    db.session.commit()
    flash(f'Teléfono actualizado para {a.matricula}.', 'success')
    return redirect(url_for('admin.alumnos'))

# RF-03: Grupos
@admin_bp.route('/grupos', methods=['GET', 'POST'])
@role_required('ADMIN')
def grupos():
    if request.method == 'POST':
        id_materia = int(request.form.get('id_materia'))
        id_docente = int(request.form.get('id_docente'))
        periodo = request.form.get('periodo', '2026-2').strip()
        cupo_maximo = int(request.form.get('cupo_maximo', 35))
        fecha_fin_str = request.form.get('fecha_fin_examenes', '').strip()
        fecha_fin = datetime.strptime(fecha_fin_str, '%Y-%m-%d').date() if fecha_fin_str else None

        g = Grupo(
            id_materia=id_materia,
            id_docente=id_docente,
            periodo=periodo,
            cupo_maximo=min(cupo_maximo, 35),
            fecha_fin_examenes=fecha_fin
        )
        db.session.add(g)
        db.session.commit()
        flash('Grupo creado correctamente.', 'success')
        return redirect(url_for('admin.grupos'))

    return render_template(
        'admin/grupos.html',
        grupos=Grupo.query.all(),
        materias=Materia.query.all(),
        docentes=Docente.query.all()
    )

# RF-02 + RN-01 (Seriación) + RN-02 (Cupo máx. 35)
@admin_bp.route('/inscripciones', methods=['GET', 'POST'])
@role_required('ADMIN')
def inscripciones():
    if request.method == 'POST':
        id_alumno = int(request.form.get('id_alumno'))
        id_grupo = int(request.form.get('id_grupo'))
        alumno = Alumno.query.get_or_404(id_alumno)
        grupo = Grupo.query.get_or_404(id_grupo)

        if Inscripcion.query.filter_by(id_alumno=id_alumno, id_grupo=id_grupo).first():
            flash('El alumno ya está inscrito en este grupo.', 'warning')
            return redirect(url_for('admin.inscripciones'))

        # RN-02: Cupo máximo 35
        inscritos_actuales = Inscripcion.query.filter_by(id_grupo=id_grupo).count()
        if inscritos_actuales >= grupo.cupo_maximo:
            flash(f'No se pudo inscribir: el grupo alcanzó su cupo máximo ({grupo.cupo_maximo} alumnos) [RN-02].', 'danger')
            return redirect(url_for('admin.inscripciones'))

        # RN-01: Validación de seriación (prerrequisitos aprobados >= 6.0)
        for req in grupo.materia.prerrequisitos:
            aprobado = (
                db.session.query(Calificacion)
                .join(Inscripcion, Calificacion.id_inscripcion == Inscripcion.id_inscripcion)
                .join(Grupo, Inscripcion.id_grupo == Grupo.id_grupo)
                .filter(
                    Inscripcion.id_alumno == id_alumno,
                    Grupo.id_materia == req.id_materia,
                    Calificacion.final >= 6.0
                ).first()
            )
            if not aprobado:
                flash(f'No se pudo inscribir: falta acreditar el prerrequisito "{req.nombre}" [RN-01].', 'danger')
                return redirect(url_for('admin.inscripciones'))

        ins = Inscripcion(id_alumno=id_alumno, id_grupo=id_grupo, fecha_inscripcion=date.today())
        db.session.add(ins)
        db.session.flush()
        db.session.add(Calificacion(id_inscripcion=ins.id_inscripcion))
        db.session.commit()
        flash(f'Inscripción exitosa de {alumno.nombre_completo} en {grupo.materia.nombre}.', 'success')
        return redirect(url_for('admin.inscripciones'))

    return render_template(
        'admin/inscripciones.html',
        alumnos=Alumno.query.all(),
        grupos=Grupo.query.all(),
        inscripciones=Inscripcion.query.order_by(Inscripcion.id_inscripcion.desc()).all()
    )

# RF-11: Auditoría de modificaciones en calificaciones
@admin_bp.route('/auditoria')
@role_required('ADMIN')
def auditoria():
    logs = AuditoriaCalificacion.query.order_by(AuditoriaCalificacion.fecha_cambio.desc()).all()
    return render_template('admin/auditoria.html', logs=logs)
