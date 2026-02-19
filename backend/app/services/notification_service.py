import resend

from app.config import settings


class NotificationService:
    def __init__(self):
        if settings.resend_api_key:
            resend.api_key = settings.resend_api_key

    async def send_email(self, to: str, subject: str, html: str) -> dict | None:
        if not settings.resend_api_key:
            return None

        params = {
            "from": "AeroLaw <notifications@aerolaw.app>",
            "to": [to],
            "subject": subject,
            "html": html,
        }
        return resend.Emails.send(params)


notification_service = NotificationService()
