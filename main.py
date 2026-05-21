"""
STARGATE - Gestion d acces vehicules
Webcam PC - capture manuelle (ESPACE) - OCR - verification RDV
"""
import cv2
from config import CAMERA_INDEX
from database import init_db, enregistrer_acces
from sqlserver import check_appointment
from process_image import extraire_matricule_depuis_image, convertir_matricule
from notifier import envoyer_alerte
from datetime import datetime

CAPTURE_PATH = "capture.jpg"


def traiter_vehicule(frame):
    cv2.imwrite(CAPTURE_PATH, frame)
    print("\nTraitement OCR en cours...")

    matricule = extraire_matricule_depuis_image(CAPTURE_PATH)
    if not matricule:
        print("Aucun matricule detecte.")
        return None, None

    date_heure = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    matricule_latin = convertir_matricule(matricule)
    print(f" Matricule (arabe) : {matricule}")
    print(f" Matricule (latin) : {matricule_latin}")
    print(f" Date              : {date_heure}")

    if check_appointment(matricule_latin):
        statut = "AUTORISE"
        print(" Statut : AUTORISE")
    else:
        statut = "REFUSE"
        print(" Statut : REFUSE")
        envoyer_alerte(matricule_latin, date_heure)

    enregistrer_acces(matricule_latin, date_heure, statut)
    print(" Enregistre!")
    return matricule_latin, statut


def main():
    init_db()
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("Impossible d ouvrir la camera")
        return

    print("=" * 50)
    print("STARGATE - Gestion Acces Vehicules")
    print("=" * 50)
    print("ESPACE = capturer et traiter | Q = quitter")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.putText(frame, "ESPACE: Capturer | Q: Quitter",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.imshow("Camera - Detection Matricule", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        elif key == ord(" "):
            matricule_latin, statut = traiter_vehicule(frame)
            if matricule_latin:
                couleur = (0, 255, 0) if statut == "AUTORISE" else (0, 0, 255)
                cv2.putText(frame, f"{matricule_latin} - {statut}",
                            (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, couleur, 2)
                cv2.imshow("Camera - Detection Matricule", frame)
            cv2.waitKey(3000)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
