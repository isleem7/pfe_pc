import os

# Base de données
DB_NAME = "acces.db"
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "acces.db")

# Paramètres OCR
LANGUES_OCR = ['ar', 'en']

# Caméra
CAMERA_INDEX = 0
# Raspberry Pi AI Camera (IMX500) - mettre à True sur Raspberry Pi
USE_PICAMERA = False