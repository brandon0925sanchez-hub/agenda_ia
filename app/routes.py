from flask import render_template, redirect, url_for, request, flash, jsonify
from app import app, db, login_manager, mail
from app.models import Usuario, Tarea
from flask_login import login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mail import Message
from datetime import datetime, timedelta
import os
import json
import google.genai as genai

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not nombre or not email or not password:
            flash('Todos los campos son obligatorios', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('La contraseña debe tener al menos 6 caracteres', 'danger')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Las contraseñas no coinciden', 'danger')
            return redirect(url_for('register'))
        
        if Usuario.query.filter_by(email=email).first():
            flash('El email ya está registrado', 'danger')
            return redirect(url_for('register'))
        
        password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        nuevo_usuario = Usuario(nombre=nombre, email=email, password_hash=password_hash)
        
        try:
            db.session.add(nuevo_usuario)
            db.session.commit()
            flash('Registro exitoso! Por favor inicia sesión', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash('Error al registrar el usuario', 'danger')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        usuario = Usuario.query.filter_by(email=email).first()
        
        if usuario and check_password_hash(usuario.password_hash, password):
            login_user(usuario)
            return redirect(url_for('dashboard'))
        else:
            flash('Email o contraseña incorrectos', 'danger')
            return redirect(url_for('login'))
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    tareas = Tarea.query.filter_by(usuario_id=current_user.id).all()
    ahora = datetime.now()
    tareas_proximas = []
    for tarea in tareas:
        if tarea.estado != 'completada':
            diferencia = tarea.fecha_limite - ahora
            if diferencia < timedelta(hours=24):
                tareas_proximas.append(tarea)
    
    completadas = len([t for t in tareas if t.estado == 'completada'])
    pendientes = len([t for t in tareas if t.estado == 'pendiente'])
    en_progreso = len([t for t in tareas if t.estado == 'en_progreso'])
    
    alta = len([t for t in tareas if t.prioridad == 'alta'])
    media = len([t for t in tareas if t.prioridad == 'media'])
    baja = len([t for t in tareas if t.prioridad == 'baja'])
    
    categorias = {}
    for t in tareas:
        if t.categoria:
            if t.categoria in categorias:
                categorias[t.categoria] += 1
            else:
                categorias[t.categoria] = 1
    
    return render_template('dashboard.html', 
                         tareas=tareas, 
                         tareas_proximas=tareas_proximas,
                         completadas=completadas,
                         pendientes=pendientes,
                         en_progreso=en_progreso,
                         alta=alta,
                         media=media,
                         baja=baja,
                         categorias=categorias)

@app.route('/tareas')
@login_required
def tareas():
    estado = request.args.get('estado')
    prioridad = request.args.get('prioridad')
    fecha = request.args.get('fecha')
    
    query = Tarea.query.filter_by(usuario_id=current_user.id)
    
    if estado:
        query = query.filter_by(estado=estado)
    if prioridad:
        query = query.filter_by(prioridad=prioridad)
    if fecha:
        try:
            fecha_date = datetime.strptime(fecha, '%Y-%m-%d')
            query = query.filter(db.func.date(Tarea.fecha_limite) == fecha_date.date())
        except:
            pass
    
    tareas = query.order_by(Tarea.fecha_limite).all()
    return render_template('tareas.html', tareas=tareas)

@app.route('/tareas/nueva', methods=['GET', 'POST'])
@login_required
def nueva_tarea():
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        descripcion = request.form.get('descripcion')
        fecha_limite_str = request.form.get('fecha_limite')
        prioridad = request.form.get('prioridad')
        estado = request.form.get('estado')
        categoria = request.form.get('categoria')
        
        if not titulo or not fecha_limite_str:
            flash('Título y fecha límite son obligatorios', 'danger')
            return redirect(url_for('nueva_tarea'))
        
        try:
            fecha_limite = datetime.strptime(fecha_limite_str, '%Y-%m-%dT%H:%M')
        except:
            flash('Formato de fecha inválido', 'danger')
            return redirect(url_for('nueva_tarea'))
        
        if fecha_limite < datetime.now():
            flash('La fecha límite no puede estar en el pasado', 'danger')
            return redirect(url_for('nueva_tarea'))
        
        nueva_tarea = Tarea(
            usuario_id=current_user.id,
            titulo=titulo,
            descripcion=descripcion,
            fecha_limite=fecha_limite,
            prioridad=prioridad,
            estado=estado,
            categoria=categoria
        )
        
        try:
            db.session.add(nueva_tarea)
            db.session.commit()
            flash('Tarea creada exitosamente', 'success')
            return redirect(url_for('tareas'))
        except Exception as e:
            db.session.rollback()
            flash('Error al crear la tarea', 'danger')
            return redirect(url_for('nueva_tarea'))
    
    return render_template('nueva_tarea.html')

@app.route('/tareas/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editar_tarea(id):
    tarea = Tarea.query.get_or_404(id)
    if tarea.usuario_id != current_user.id:
        flash('No tienes permiso para editar esta tarea', 'danger')
        return redirect(url_for('tareas'))
    
    if request.method == 'POST':
        tarea.titulo = request.form.get('titulo')
        tarea.descripcion = request.form.get('descripcion')
        tarea.fecha_limite = datetime.strptime(request.form.get('fecha_limite'), '%Y-%m-%dT%H:%M')
        tarea.prioridad = request.form.get('prioridad')
        tarea.estado = request.form.get('estado')
        tarea.categoria = request.form.get('categoria')
        
        try:
            db.session.commit()
            flash('Tarea actualizada exitosamente', 'success')
            return redirect(url_for('tareas'))
        except Exception as e:
            db.session.rollback()
            flash('Error al actualizar la tarea', 'danger')
    
    return render_template('editar_tarea.html', tarea=tarea)

@app.route('/tareas/<int:id>/toggle-completar', methods=['POST'])
@login_required
def toggle_completar_tarea(id):
    tarea = Tarea.query.get_or_404(id)
    if tarea.usuario_id != current_user.id:
        flash('No tienes permiso para modificar esta tarea', 'danger')
        return redirect(url_for('tareas'))
    
    # Cambiar estado entre completada y pendiente
    if tarea.estado == 'completada':
        tarea.estado = 'pendiente'
    else:
        tarea.estado = 'completada'
    
    try:
        db.session.commit()
        flash('Estado de tarea actualizado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al actualizar la tarea', 'danger')
    
    return redirect(request.referrer or url_for('tareas'))

@app.route('/tareas/<int:id>/toggle-en-progreso', methods=['POST'])
@login_required
def toggle_en_progreso_tarea(id):
    tarea = Tarea.query.get_or_404(id)
    if tarea.usuario_id != current_user.id:
        flash('No tienes permiso para modificar esta tarea', 'danger')
        return redirect(url_for('tareas'))
    
    # Cambiar estado a en_progreso
    tarea.estado = 'en_progreso'
    
    try:
        db.session.commit()
        flash('Tarea marcada como en proceso exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al actualizar la tarea', 'danger')
    
    return redirect(request.referrer or url_for('tareas'))

@app.route('/tareas/<int:id>/eliminar', methods=['POST'])
@login_required
def eliminar_tarea(id):
    tarea = Tarea.query.get_or_404(id)
    if tarea.usuario_id != current_user.id:
        flash('No tienes permiso para eliminar esta tarea', 'danger')
        return redirect(url_for('tareas'))
    
    try:
        db.session.delete(tarea)
        db.session.commit()
        flash('Tarea eliminada exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al eliminar la tarea', 'danger')
    
    return redirect(url_for('tareas'))

@app.route('/calendario')
@login_required
def calendario():
    return render_template('calendario.html')

@app.route('/api/tareas')
@login_required
def api_tareas():
    tareas = Tarea.query.filter_by(usuario_id=current_user.id).all()
    eventos = []
    for tarea in tareas:
        color = '#3788d8'
        if tarea.prioridad == 'alta':
            color = '#dc3545'
        elif tarea.prioridad == 'media':
            color = '#ffc107'
        elif tarea.prioridad == 'baja':
            color = '#198754'
        
        eventos.append({
            'id': tarea.id,
            'title': tarea.titulo,
            'start': tarea.fecha_limite.isoformat(),
            'color': color,
            'description': tarea.descripcion
        })
    return jsonify(eventos)

@app.route('/estadisticas')
@login_required
def estadisticas():
    tareas = Tarea.query.filter_by(usuario_id=current_user.id).all()
    
    completadas = len([t for t in tareas if t.estado == 'completada'])
    pendientes = len([t for t in tareas if t.estado == 'pendiente'])
    en_progreso = len([t for t in tareas if t.estado == 'en_progreso'])
    
    alta = len([t for t in tareas if t.prioridad == 'alta'])
    media = len([t for t in tareas if t.prioridad == 'media'])
    baja = len([t for t in tareas if t.prioridad == 'baja'])
    
    categorias = {}
    for t in tareas:
        if t.categoria:
            if t.categoria in categorias:
                categorias[t.categoria] += 1
            else:
                categorias[t.categoria] = 1
    
    return render_template('estadisticas.html',
                         completadas=completadas,
                         pendientes=pendientes,
                         en_progreso=en_progreso,
                         alta=alta,
                         media=media,
                         baja=baja,
                         categorias=categorias)

@app.route('/api/tareas-proximas')
@login_required
def api_tareas_proximas():
    tareas = Tarea.query.filter_by(usuario_id=current_user.id).all()
    ahora = datetime.now()
    threshold = timedelta(minutes=int(os.getenv('REMINDER_THRESHOLD', 30)))
    tareas_proximas = []
    
    for tarea in tareas:
        if tarea.estado != 'completada':
            diferencia = tarea.fecha_limite - ahora
            if timedelta(0) <= diferencia <= threshold:
                tareas_proximas.append({
                    'id': tarea.id,
                    'titulo': tarea.titulo,
                    'descripcion': tarea.descripcion,
                    'fecha_limite': tarea.fecha_limite.strftime('%d/%m/%Y %H:%M'),
                    'minutos_restantes': int(diferencia.total_seconds() / 60)
                })
    
    return jsonify(tareas_proximas)

def revisar_tareas_y_enviar_correos():
    """Función ejecutada por el scheduler cada minuto para revisar y enviar recordatorios por email"""
    from app import app  # Importar dentro de la función para evitar importación circular
    with app.app_context():  # Necesario para acceder a la base de datos en un thread separado
        ahora = datetime.now()
        threshold = timedelta(minutes=int(os.getenv('REMINDER_THRESHOLD', 30)))
        
        tareas = Tarea.query.filter(
            Tarea.estado != 'completada',
            Tarea.notificacion_enviada == False
        ).all()
        
        for tarea in tareas:
            diferencia = tarea.fecha_limite - ahora
            if timedelta(0) <= diferencia <= threshold:
                usuario = Usuario.query.get(tarea.usuario_id)
                if usuario and usuario.email:
                    try:
                        msg = Message(
                            subject=f'⏰ Recordatorio: Tu tarea "{tarea.titulo}" está por vencer!',
                            recipients=[usuario.email],
                            html=f'''
                                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
                                    <h2 style="color: #2563eb;">¡Tu tarea está por vencer!</h2>
                                    <h3 style="color: #1e293b;">{tarea.titulo}</h3>
                                    {f'<p style="color: #475569;">{tarea.descripcion}</p>' if tarea.descripcion else ''}
                                    <p style="font-size: 16px; color: #64748b;">
                                        <strong>Fecha límite:</strong> {tarea.fecha_limite.strftime('%d/%m/%Y %H:%M')}
                                    </p>
                                    {f'<p style="color: #64748b;"><strong>Categoría:</strong> {tarea.categoria}</p>' if tarea.categoria else ''}
                                    <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #e2e8f0;">
                                        <p style="color: #94a3b8; font-size: 12px;">
                                            Este es un correo automático de Agenda Inteligente.
                                        </p>
                                    </div>
                                </div>
                            '''
                        )
                        mail.send(msg)
                        tarea.notificacion_enviada = True
                        db.session.commit()
                        print(f"Correo de recordatorio enviado a {usuario.email} para tarea {tarea.id}")
                    except Exception as e:
                        print(f"Error al enviar correo a {usuario.email}: {e}")
                        db.session.rollback()


@app.route('/api/chat', methods=['POST'])
@login_required
def chat():
    data = request.get_json()
    user_message = data.get('message')
    
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    try:
        # Configure Gemini
        gemini_api_key = os.getenv('GEMINI_API_KEY')
        if not gemini_api_key:
            return jsonify({'error': 'GEMINI_API_KEY not configured'}), 500
        
        import google.genai as genai
        client = genai.Client(api_key=gemini_api_key)
        
        # Get current datetime for context
        ahora = datetime.now()
        prompt = f"""Eres un asistente que ayuda a crear tareas. El usuario te enviará un mensaje natural y debes devolver SOLAMENTE un JSON válido con los siguientes campos:
- titulo: string (título de la tarea, obligatorio)
- descripcion: string (descripción de la tarea, puede ser vacío)
- fecha_limite: string en formato ISO 8601 (YYYY-MM-DDTHH:MM, obligatorio, basado en la fecha y hora actual: {ahora.isoformat()})
- prioridad: string, uno de: "alta", "media", "baja" (obligatorio, por defecto "media")
- categoria: string (categoría de la tarea, puede ser vacío)

NO incluyas ningún texto adicional ni markdown, solo el JSON.

Mensaje del usuario: {user_message}"""
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        response_text = response.text.strip()
        
        # Clean response in case it has markdown code blocks
        if response_text.startswith('```json'):
            response_text = response_text[7:]
        if response_text.startswith('```'):
            response_text = response_text[3:]
        if response_text.endswith('```'):
            response_text = response_text[:-3]
        
        task_data = json.loads(response_text.strip())
        
        # Create the task
        nueva_tarea = Tarea(
            usuario_id=current_user.id,
            titulo=task_data['titulo'],
            descripcion=task_data.get('descripcion', ''),
            fecha_limite=datetime.fromisoformat(task_data['fecha_limite']),
            prioridad=task_data.get('prioridad', 'media'),
            estado='pendiente',
            categoria=task_data.get('categoria', '')
        )
        
        db.session.add(nueva_tarea)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'task': {
                'id': nueva_tarea.id,
                'titulo': nueva_tarea.titulo,
                'descripcion': nueva_tarea.descripcion,
                'fecha_limite': nueva_tarea.fecha_limite.isoformat(),
                'prioridad': nueva_tarea.prioridad,
                'categoria': nueva_tarea.categoria
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
