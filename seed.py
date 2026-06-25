from app import app, db
from app.models import Usuario, Tarea
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

def seed_data():
    with app.app_context():
        db.create_all()
        
        usuario1 = Usuario(
            nombre='Juan Pérez',
            email='juan@example.com',
            password_hash=generate_password_hash('123456', method='pbkdf2:sha256')
        )
        
        usuario2 = Usuario(
            nombre='María García',
            email='maria@example.com',
            password_hash=generate_password_hash('123456', method='pbkdf2:sha256')
        )
        
        db.session.add(usuario1)
        db.session.add(usuario2)
        db.session.commit()
        
        tareas_usuario1 = [
            Tarea(
                usuario_id=usuario1.id,
                titulo='Terminar proyecto Flask',
                descripcion='Completar la aplicación de Agenda Inteligente',
                fecha_limite=datetime.utcnow() + timedelta(hours=5),
                prioridad='alta',
                estado='en_progreso',
                categoria='Trabajo'
            ),
            Tarea(
                usuario_id=usuario1.id,
                titulo='Comprar groceries',
                descripcion='Leche, pan, huevos',
                fecha_limite=datetime.utcnow() + timedelta(days=1),
                prioridad='media',
                estado='pendiente',
                categoria='Personal'
            ),
            Tarea(
                usuario_id=usuario1.id,
                titulo='Estudiar Python',
                descripcion='Repasar conceptos de OOP',
                fecha_limite=datetime.utcnow() + timedelta(days=3),
                prioridad='baja',
                estado='pendiente',
                categoria='Estudios'
            ),
            Tarea(
                usuario_id=usuario1.id,
                titulo='Ir al gimnasio',
                descripcion='Rutina de piernas',
                fecha_limite=datetime.utcnow() + timedelta(hours=2),
                prioridad='alta',
                estado='pendiente',
                categoria='Salud'
            )
        ]
        
        tareas_usuario2 = [
            Tarea(
                usuario_id=usuario2.id,
                titulo='Reunión con equipo',
                descripcion='Discutir objetivos del trimestre',
                fecha_limite=datetime.utcnow() + timedelta(days=1),
                prioridad='alta',
                estado='en_progreso',
                categoria='Trabajo'
            ),
            Tarea(
                usuario_id=usuario2.id,
                titulo='Enviar reporte mensual',
                descripcion='Reportes de ventas',
                fecha_limite=datetime.utcnow() + timedelta(days=2),
                prioridad='media',
                estado='pendiente',
                categoria='Trabajo'
            )
        ]
        
        for tarea in tareas_usuario1 + tareas_usuario2:
            db.session.add(tarea)
        
        db.session.commit()
        print('Datos de prueba creados exitosamente!')
        print('Usuarios:')
        print('  juan@example.com / 123456')
        print('  maria@example.com / 123456')

if __name__ == '__main__':
    seed_data()
