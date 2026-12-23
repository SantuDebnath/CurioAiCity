import smtplib
from email.message import EmailMessage
from datetime import datetime


def send_email(
    report: str,
    sender: str,
    password: str,
    receiver: str,
    period: str = "Daily",
) -> None:
    message = EmailMessage()
    if period not in {"Daily", "Weekly"}:
        raise ValueError("Email briefing period must be Daily or Weekly")
    message["Subject"] = f"{period} AI Brief - {datetime.now():%Y-%m-%d}"
    message["From"] = sender
    message["To"] = receiver
    message.set_content(report)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
        smtp.login(sender, password)
        smtp.send_message(message)
