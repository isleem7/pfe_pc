import pyodbc
from datetime import datetime, timedelta

# SQL Server connection using Windows Authentication
CONNECTION_STRING = (
    "DRIVER={SQL Server};"
    "SERVER=ISLEMMAHMOUDI04;"
    "DATABASE=mercedes;"
    "Trusted_Connection=yes;"
)

def check_appointment(matricule: str) -> bool:
    """
    Retourne True si le matricule a un rendez-vous aujourd'hui
    dans une plage de ±30 minutes par rapport à l'heure actuelle.
    Vérifie les deux formes RS et rs (insensible à la casse).
    """
    try:
        conn = pyodbc.connect(CONNECTION_STRING, timeout=5)
        cursor = conn.cursor()
        now = datetime.now()
        window_start = now - timedelta(minutes=30)
        window_end   = now + timedelta(minutes=30)

        print(f"[SQL Server] Recherche matricule: '{matricule}'")
        print(f"[SQL Server] Plage horaire: {window_start.strftime('%H:%M')} - {window_end.strftime('%H:%M')}")

        cursor.execute("""
            SELECT Cars_Mat, StartDate FROM Appointments
            WHERE UPPER(Cars_Mat) = UPPER(?)
              AND CAST(StartDate AS DATE) = CAST(GETDATE() AS DATE)
              AND StartDate >= ? AND StartDate <= ?
        """, (matricule, window_start, window_end))

        row = cursor.fetchone()
        print(f"[SQL Server] Résultat: {row}")
        conn.close()
        return row is not None
    except Exception as e:
        print(f"[SQL Server] Erreur: {e}")
        return False