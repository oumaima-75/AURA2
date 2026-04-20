import sqlite3
import datetime

DB_NAME = "xcare_telemetry.db"

def init_db():
    """Initialise la base de données et crée la table si elle n'existe pas."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            timestamp TEXT,
            action_type TEXT,
            current_xp INTEGER,
            avatar_health INTEGER,
            hints_used INTEGER,
            drift_detected BOOLEAN
        )
    ''')
    conn.commit()
    conn.close()

def log_interaction(student_id, action_type, xp, health, hints, drift):
    """Enregistre une action de l'élève dans la base de données."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
        INSERT INTO interactions (student_id, timestamp, action_type, current_xp, avatar_health, hints_used, drift_detected)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (student_id, timestamp, action_type, xp, health, hints, drift))
    conn.commit()
    conn.close()

def get_latest_drift_alert():
    """Récupère la dernière alerte (drift_detected = True) pour le dashboard enseignant."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT student_id, timestamp, current_xp, avatar_health, hints_used 
        FROM interactions 
        WHERE drift_detected = 1 
        ORDER BY timestamp DESC LIMIT 1
    ''')
    row = cursor.fetchone()
    conn.close()
    return row