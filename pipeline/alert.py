"""Alerte au Data Engineer.
- Toujours : ecrit un fichier dans alerts/
- Si ALERT_WEBHOOK_URL est defini (Discord ou Slack) : envoie un message
- Si SMTP_HOST, SMTP_USER, SMTP_PASSWORD, ALERT_EMAIL_TO sont definis : envoie un email"""
import json, os, smtplib, urllib.request
from datetime import datetime
from email.message import EmailMessage
from config import ROOT

def send_alert(step: str, details: str):
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    msg = f"[ALERTE DATA QUALITY] Echec a l'etape : {step}\nDate : {ts}\n\n{details[-3000:]}"

    folder = ROOT / "alerts"; folder.mkdir(exist_ok=True)
    path = folder / f"alert_{ts}.log"
    path.write_text(msg, encoding="utf-8")
    print(f"\n*** ALERTE envoyee au Data Engineer -> {path}")

    url = os.getenv("ALERT_WEBHOOK_URL")
    if url:
        key = "content" if "discord" in url else "text"
        req = urllib.request.Request(url, data=json.dumps({key: msg[:1900]}).encode(),
                                     headers={"Content-Type": "application/json"})
        try: urllib.request.urlopen(req, timeout=10); print("*** Webhook envoye")
        except Exception as e: print(f"*** Webhook echoue : {e}")

    if all(os.getenv(k) for k in ["SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "ALERT_EMAIL_TO"]):
        m = EmailMessage()
        m["Subject"] = f"[ALERTE] Pipeline data - echec {step}"
        m["From"] = os.getenv("SMTP_USER"); m["To"] = os.getenv("ALERT_EMAIL_TO")
        m.set_content(msg)
        try:
            with smtplib.SMTP(os.getenv("SMTP_HOST"), int(os.getenv("SMTP_PORT", "587"))) as s:
                s.starttls(); s.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASSWORD")); s.send_message(m)
            print("*** Email envoye")
        except Exception as e: print(f"*** Email echoue : {e}")
