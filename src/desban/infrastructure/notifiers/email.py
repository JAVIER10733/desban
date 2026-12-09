from __future__ import annotations

import smtplib
from email.message import EmailMessage

from desban.domain.ports.notifier import Notifier


class SmtpEmailNotifier(Notifier):
    def __init__(
        self,
        *,
        host: str,
        port: int,
        user: str,
        password: str,
        mail_from: str,
    ) -> None:
        self._host = host
        self._port = port
        self._user = user
        self._password = password
        self._from = mail_from

    async def enviar(self, *, destino: str, asunto: str, cuerpo: str) -> bool:
        msg = EmailMessage()
        msg["From"] = self._from
        msg["To"] = destino
        msg["Subject"] = asunto
        msg.set_content(cuerpo)
        try:
            with smtplib.SMTP(self._host, self._port, timeout=10) as s:
                if self._user:
                    s.starttls()
                    s.login(self._user, self._password)
                s.send_message(msg)
            return True
        except smtplib.SMTPException:
            return False