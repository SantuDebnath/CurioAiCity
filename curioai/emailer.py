import smtplib
from email.message import EmailMessage
from datetime import datetime


def send_email(
    report: str,
    sender: str,
    password: str,
    receiver: str,
) -> None:
    message = EmailMessage()
    message["Subject"] = f"Daily AI Brief - {datetime.now():%Y-%m-%d}"
    message["From"] = sender
    message["To"] = receiver
    message.set_content(report)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
        smtp.login(sender, password)
        smtp.send_message(message)
