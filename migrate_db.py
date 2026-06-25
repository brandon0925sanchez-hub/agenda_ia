from app import app, db
from app.models import Tarea
import sqlite3
import os

db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'instance', 'agenda.db')

print("Verificando base de datos...")

# Verificar si la columna ya existe
conn = sqlite3.connect(db_path)
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(tareas)")
columns = [column[1] for column in cursor.fetchall()]

if 'notificacion_enviada' not in columns:
    print("Agregando columna notificacion_enviada...")
    cursor.execute("ALTER TABLE tareas ADD COLUMN notificacion_enviada BOOLEAN DEFAULT 0 NOT NULL")
    conn.commit()
    print("Columna agregada exitosamente!")
else:
    print("La columna notificacion_enviada ya existe!")

conn.close()

print("Migración completada!")
