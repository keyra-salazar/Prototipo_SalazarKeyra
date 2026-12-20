from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models import db, Docente, Grupo, Inscripcion, Calificacion, Asistencia, AuditoriaCalificacion
from app.decorators import role_required

docente_bp = Blueprint('docente', __name__, url_prefix='/docente')

@docente_bp.route('/')
@role_required('DOCENTE')
def dashboard():
    doc = Docente.query.filter_by(id_usuario=session['user_id']).first_or_404()
    return render_template('docente/dashboard.html', docente=doc, grupos=doc.grupos)

@docente_bp.route('/grupo/<int:id_grupo>/calificaciones', methods=['GET', 'POST'])
@role_required('DOCENTE', 'ADMIN')
def calificaciones(id_grupo):
    grupo = Grupo.query.get_or_404(id_grupo)
    cerrado = grupo.esta_cerrado_para_captura()

    if request.method == 'POST':
        if cerrado:
            flash('El periodo de captura cerró automáticamente (5 días hábiles post-exámenes) [RN-03].', 'danger')
            return redirect(url_for('docente.calificaciones', id_grupo=id_grupo))

        for ins in grupo.inscripciones:
            cal = ins.calificacion
            if not cal:
                cal = Calificacion(id_inscripcion=ins.id_inscripcion)
                db.session.add(cal)
                db.session.flush()

            p1 = request.form.get(f'p1_{ins.id_inscripcion}')
            p2 = request.form.get(f'p2_{ins.id_inscripcion}')
            anterior = cal.final

            if p1 is not None and p1 != '':
                cal.parcial_1 = max(0.0, min(10.0, float(p1)))
            if p2 is not None and p2 != '':
                cal.parcial_2 = max(0.0, min(10.0, float(p2)))

            if cal.parcial_1 is not None and cal.parcial_2 is not None:
                cal.final = round((cal.parcial_1 + cal.parcial_2) / 2, 2)

            # RF-11: Auditoría de cambios en calificación final
            if cal.final != anterior:
                db.session.add(AuditoriaCalificacion(
                    id_calificacion=cal.id_calificacion,
                    id_usuario=session['user_id'],
                    valor_anterior=anterior,
                    valor_nuevo=cal.final
                ))

        db.session.commit()
        flash('Calificaciones guardadas y auditadas correctamente.', 'success')
        return redirect(url_for('docente.calificaciones', id_grupo=id_grupo))

    return render_template('docente/calificaciones.html', grupo=grupo, cerrado=cerrado)

@docente_bp.route('/grupo/<int:id_grupo>/asistencia', methods=['GET', 'POST'])
@role_required('DOCENTE', 'ADMIN')
def asistencia(id_grupo):
    grupo = Grupo.query.get_or_404(id_grupo)
    if request.method == 'POST':
        fecha_hoy = date.today()
        for ins in grupo.inscripciones:
            estado = request.form.get(f'est_{ins.id_inscripcion}', 'PRESENTE')
            db.session.add(Asistencia(id_inscripcion=ins.id_inscripcion, fecha=fecha_hoy, estado=estado))
        db.session.commit()
        flash('Asistencia del día registrada.', 'success')
        return redirect(url_for('docente.asistencia', id_grupo=id_grupo))

    return render_template('docente/asistencia.html', grupo=grupo, hoy=date.today())
