import smtplib
import random
import string
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

GMAIL_USER = os.getenv("GMAIL_USER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

def generar_codigo() -> str:
    return ''.join(random.choices(string.digits, k=6))

def enviar_codigo_verificacion(email_destino: str, codigo: str, nombre: str):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = "🐾 Verifica tu correo — PetCare Shop"
    msg["From"] = GMAIL_USER
    msg["To"] = email_destino

    html = f"""
    <div style="font-family:sans-serif;max-width:480px;margin:auto;padding:32px;background:#FFF8F0;border-radius:16px;">
      <h2 style="color:#1C0A00;">🐾 PetCare <span style="color:#F59E0B;">Shop</span></h2>
      <p style="color:#6B4C2A;">Hola <strong>{nombre}</strong>, gracias por registrarte.</p>
      <p style="color:#6B4C2A;">Tu código de verificación es:</p>
      <div style="font-size:40px;font-weight:bold;letter-spacing:12px;color:#1C0A00;
                  background:#fff;border:2px solid #F59E0B;border-radius:12px;
                  padding:20px;text-align:center;margin:24px 0;">
        {codigo}
      </div>
      <p style="color:#9B7B5A;font-size:13px;">Este código expira en <strong>10 minutos</strong>.</p>
      <p style="color:#9B7B5A;font-size:12px;">Si no creaste esta cuenta, ignora este correo.</p>
    </div>
    """

    msg.attach(MIMEText(html, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_USER, email_destino, msg.as_string())
