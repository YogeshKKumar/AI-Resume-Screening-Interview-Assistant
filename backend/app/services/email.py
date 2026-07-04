import smtplib
from email.message import EmailMessage

from jinja2 import Template

from app.core.config import get_settings


INVITE_TEMPLATE = Template(
    """
    <div style="font-family:Inter,Arial,sans-serif;line-height:1.6;color:#111827">
      <h2>{{ title }}</h2>
      <p>Hello {{ name }},</p>
      <p>{{ body }}</p>
      <p><a href="{{ action_url }}" style="background:#111827;color:white;padding:12px 16px;border-radius:8px;text-decoration:none">Open details</a></p>
    </div>
    """
)


class EmailService:
    def send(self, to: str, subject: str, title: str, name: str, body: str, action_url: str = "#") -> None:
        settings = get_settings()
        msg = EmailMessage()
        msg["From"] = str(settings.smtp_from)
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(f"{title}\n\n{name},\n\n{body}\n{action_url}")
        msg.add_alternative(INVITE_TEMPLATE.render(title=title, name=name, body=body, action_url=action_url), subtype="html")
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as smtp:
            if settings.smtp_username and settings.smtp_password:
                smtp.starttls()
                smtp.login(settings.smtp_username, settings.smtp_password)
            smtp.send_message(msg)
