import cv2
import sys
import re
from database import init_db, enregistrer_acces
from config import LANGUES_OCR
from sqlserver import check_appointment
from notifier import envoyer_alerte
from datetime import datetime
import easyocr

VARIANTES_TUNIS = [
    "تونس", "تنىن", "تنس", "تونىن", "توس", "تنين",
    "ونىن", "ونس", "وىن", "تون", "تونت", "تومت",
    "تونىت", "تنن", "تونن", "تنت", "TUNIS", "TU"
]
VARIANTES_NT = ["نت", "نة", "نب", "نن", "نات", "ناث", "NT"]

_reader = None

def get_reader():
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(LANGUES_OCR, gpu=False)
    return _reader

def nettoyer(texte):
    arabes = "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"
    for i, a in enumerate(arabes):
        texte = texte.replace(a, str(i))
    return texte

def convertir_matricule(matricule):
    m = re.match(r"(\d{3})\s*[\u062a\u0648\u0646\u0633]+\s*(\d{4})", matricule)
    if m:
        return f"{m.group(2)}TU{m.group(1)}"
    m = re.match(r"(\d+)\s*[\u0646\u062a\u0629\u0628\u0646]+", matricule)
    if m:
        return f"RS{m.group(1)}"
    return matricule

def extraire_matricule_depuis_image(image_path):
    img = cv2.imread(image_path)
    if img is None:
        print(f"Image non trouvee: {image_path}")
        return None

    img3 = cv2.resize(img, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    gray = cv2.cvtColor(img3, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    r1 = get_reader().readtext(img3, detail=0)
    r2 = get_reader().readtext(cv2.equalizeHist(gray), detail=0)
    r3 = get_reader().readtext(thresh, detail=0)
    resultats = list(dict.fromkeys(r1 + r2 + r3))
    print(f"OCR: {resultats}")

    resultats = [nettoyer(r) for r in resultats]
    a_tunis = any(v in r for r in resultats for v in VARIANTES_TUNIS)
    a_nt = any(v in r for r in resultats for v in VARIANTES_NT)

    for r in resultats:
        match = re.search(r"(\d{3})\D{0,10}(\d{4})", r)
        if match:
            return match.group(1) + " \u062a\u0648\u0646\u0633 " + match.group(2)

    groupes_3, groupes_4, groupes_6 = [], [], []
    for r in resultats:
        for g in re.findall(r"\d+", r):
            if len(g) == 3: groupes_3.append(g)
            elif len(g) == 4: groupes_4.append(g)
            elif len(g) == 6: groupes_6.append(g)

    groupes_3 = list(dict.fromkeys(groupes_3))
    groupes_4 = list(dict.fromkeys(groupes_4))
    groupes_6 = list(dict.fromkeys(groupes_6))

    if a_tunis and groupes_3 and groupes_4:
        return groupes_3[0] + " \u062a\u0648\u0646\u0633 " + groupes_4[0]
    if a_nt and len(groupes_6) == 1:
        return groupes_6[0] + " \u0646\u062a"
    if len(groupes_6) == 1:
        return groupes_6[0] + " \u0646\u062a"

    return None

def traiter_image(image_path):
    init_db()
    print("=" * 50)
    print(f"Traitement: {image_path}")
    print("=" * 50)

    matricule = extraire_matricule_depuis_image(image_path)
    if not matricule:
        print("Aucun matricule detecte.")
        return

    date_heure = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    matricule_latin = convertir_matricule(matricule)
    print(f"Matricule (arabe) : {matricule}")
    print(f"Matricule (latin) : {matricule_latin}")
    print(f"Date              : {date_heure}")

    if check_appointment(matricule_latin):
        statut = "AUTORISE"
        print("Statut : AUTORISE")
    else:
        statut = "REFUSE"
        print("Statut : REFUSE")
        envoyer_alerte(matricule_latin, date_heure)

    enregistrer_acces(matricule_latin, date_heure, statut)
    print("Enregistre!")

if __name__ == "__main__":
    image_path = sys.argv[1] if len(sys.argv) > 1 else "capture.jpg"
    traiter_image(image_path)
