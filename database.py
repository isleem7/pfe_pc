import sqlite3
import os
from config import DB_NAME

DB_FOLDER = "database"

def _get_db_path():
    base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, DB_FOLDER, DB_NAME)

def init_db():
    db_path = _get_db_path()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS acces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matricule TEXT NOT NULL,
            date_heure TEXT NOT NULL,
            statut TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def enregistrer_acces(matricule, date_heure, statut="AUTORISÉ"):
    conn = sqlite3.connect(_get_db_path())
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO acces (matricule, date_heure, statut)
        VALUES (?, ?, ?)
    """, (matricule, date_heure, statut))
    conn.commit()
    conn.close()

def get_all_acces():
    conn = sqlite3.connect(_get_db_path())
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT matricule, date_heure, statut
        FROM acces
        ORDER BY date_heure DESC
        LIMIT 100
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows