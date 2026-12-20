from io import BytesIO
from flask import Blueprint, render_template, session, send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from app.models import Alumno, Grupo
from app.decorators import role_required

estudiante_bp = Blueprint('estudiante', __name__, url_prefix='/estudiante')

@estudiante_bp.route('/')
@role_required('ESTUDIANTE')
def dashboard():
    alumno = Alumno.query.filter_by(id_usuario=session['user_id']).first_or_404()
    return render_template('estudiante/dashboard.html', alumno=alumno)

@estudiante_bp.route('/boleta/pdf')
@role_required('ESTUDIANTE', 'ADMIN')
def boleta_pdf():
    alumno = Alumno.query.filter_by(id_usuario=session['user_id']).first()
    if not alumno:
        alumno = Alumno.query.first_or_404()

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, 750, "Sistema Integral de Control Escolar (SICE) - Boleta Oficial")
    c.setFont("Helvetica", 11)
    c.drawString(50, 725, f"Alumno: {alumno.nombre_completo}   |   Matrícula: {alumno.matricula}")
    c.line(50, 715, 560, 715)

    y = 690
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Materia")
    c.drawString(300, y, "Parcial 1")
    c.drawString(380, y, "Parcial 2")
    c.drawString(460, y, "Final")
    y -= 20

    c.setFont("Helvetica", 10)
    for ins in alumno.inscripciones:
        cal = ins.calificacion
        c.drawString(50, y, ins.grupo.materia.nombre[:38])
        c.drawString(300, y, str(cal.parcial_1 if cal and cal.parcial_1 is not None else "-"))
        c.drawString(380, y, str(cal.parcial_2 if cal and cal.parcial_2 is not None else "-"))
        c.drawString(460, y, str(cal.final if cal and cal.final is not None else "-"))
        y -= 18

    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"boleta_{alumno.matricula}.pdf", mimetype='application/pdf')

@estudiante_bp.route('/grupo/<int:id_grupo>/lista/pdf')
@role_required('DOCENTE', 'ADMIN')
def lista_grupo_pdf(id_grupo):
    grupo = Grupo.query.get_or_404(id_grupo)
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, 750, f"Lista / Acta de Grupo - {grupo.materia.nombre}")
    c.setFont("Helvetica", 11)
    c.drawString(50, 725, f"Docente: {grupo.docente.nombre_completo}   |   Periodo: {grupo.periodo}")
    c.line(50, 715, 560, 715)

    y = 690
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Matrícula")
    c.drawString(180, y, "Nombre del Alumno")
    c.drawString(460, y, "Cal. Final")
    y -= 20

    c.setFont("Helvetica", 10)
    for ins in grupo.inscripciones:
        cal = ins.calificacion
        c.drawString(50, y, ins.alumno.matricula)
        c.drawString(180, y, ins.alumno.nombre_completo[:40])
        c.drawString(460, y, str(cal.final if cal and cal.final is not None else "-"))
        y -= 18

    c.save()
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"acta_grupo_{grupo.id_grupo}.pdf", mimetype='application/pdf')
