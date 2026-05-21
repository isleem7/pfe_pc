import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Configuration Gmail
GMAIL_SENDER   = "islemmariem20@gmail.com"
GMAIL_PASSWORD = "nzlrvcokqialyyom"
RESPONSABLE    = "islemmariem20@gmail.com"

def envoyer_alerte(matricule: str, date_heure: str):
    """Envoie un email d'alerte au responsable quand un accès est refusé."""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"🚨 Accès Refusé - Véhicule {matricule}"
        msg["From"]    = GMAIL_SENDER
        msg["To"]      = RESPONSABLE

        corps = f"""
        <html><body style="font-family:Arial,sans-serif;background:#f4f4f4;padding:20px;">
        <div style="max-width:500px;margin:auto;background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,0.1);">
            <div style="background:#dc2626;padding:20px;text-align:center;">
                <h2 style="color:#fff;margin:0;">🚨 ACCÈS REFUSÉ</h2>
            </div>
            <div style="padding:24px;">
                <p style="color:#333;font-size:15px;">Un véhicule a tenté d'entrer dans la société sans rendez-vous valide.</p>
                <table style="width:100%;margin-top:16px;border-collapse:collapse;">
                    <tr style="background:#f9f9f9;">
                        <td style="padding:10px;color:#666;font-size:13px;">Matricule</td>
                        <td style="padding:10px;font-weight:bold;color:#111;font-size:14px;">{matricule}</td>
                    </tr>
                    <tr>
                        <td style="padding:10px;color:#666;font-size:13px;">Date & Heure</td>
                        <td style="padding:10px;font-weight:bold;color:#111;font-size:14px;">{date_heure}</td>
                    </tr>
                    <tr style="background:#f9f9f9;">
                        <td style="padding:10px;color:#666;font-size:13px;">Statut</td>
                        <td style="padding:10px;font-weight:bold;color:#dc2626;font-size:14px;">REFUSÉ</td>
                    </tr>
                </table>
                <p style="color:#888;font-size:12px;margin-top:20px;">
                    Système STARGATE - Gestion d'accès véhicules
                </p>
            </div>
        </div>
        </body></html>
        """

        msg.attach(MIMEText(corps, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_SENDER, GMAIL_PASSWORD)
            server.sendmail(GMAIL_SENDER, RESPONSABLE, msg.as_string())

        print(f"[EMAIL] Alerte envoyée à {RESPONSABLE}")

    except Exception as e:
        print(f"[EMAIL] Erreur envoi: {e}")