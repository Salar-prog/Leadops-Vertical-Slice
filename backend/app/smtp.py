from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
import ssl
from dataclasses import dataclass

logger = logging.getLogger("leadops-smtp")

@dataclass
class SMTPConfig:
    host: str
    username: str
    password: str
    from_email: str
    port: int = 587
    use_tls: bool = True
    timeout: int = 30

class SMTPResponse(BaseModel):
    success: bool
    message_id: Optional[str] = None
    recipient: str
    sent_at: datetime
    error_message: Optional[str] = None
    response_data: Dict[str, Any] = {}

class EmailService:
    def __init__(self, config: SMTPConfig):
        self.config = config

    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        reply_to: Optional[str] = None,
        attachments: Optional[List[Dict[str, Any]]] = None
    ) -> SMTPResponse:
        """Send an email using SMTP."""
        try:
            # Validate recipient
            if not self._validate_email_address(to_email):
                return SMTPResponse(
                    success=False,
                    message_id=None,
                    recipient=to_email,
                    sent_at=datetime.utcnow(),
                    error_message="Invalid recipient email address"
                )

            # Create message
            message = self._create_message(
                to_email=to_email,
                subject=subject,
                body=body,
                html_body=html_body,
                cc=cc,
                bcc=bcc,
                reply_to=reply_to,
                attachments=attachments
            )

            # Send email
            message_id = self._send_message(message)

            return SMTPResponse(
                success=True,
                message_id=message_id,
                recipient=to_email,
                sent_at=datetime.utcnow(),
                error_message=None,
                response_data={"message_id": message_id}
            )

        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return SMTPResponse(
                success=False,
                message_id=None,
                recipient=to_email,
                sent_at=datetime.utcnow(),
                error_message=str(e)
            )

    def _validate_email_address(self, email: str) -> bool:
        """Validate email address format."""
        import re
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(email_regex, email))

    def _create_message(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        reply_to: Optional[str] = None
    ) -> MIMEMultipart:
        """Create MIME message."""
        message = MIMEMultipart("mixed")
        message["From"] = self.config.from_email
        message["To"] = to_email
        message["Subject"] = subject

        if cc:
            message["Cc"] = ", ".join(cc)

        if reply_to:
            message["Reply-To"] = reply_to

        # Add body
        if html_body:
            # Multipart/alternative for HTML and plain text
            alternative = MIMEMultipart("alternative")
            alternative.attach(MIMEText(body, "plain"))
            alternative.attach(MIMEText(html_body, "html"))
            message.attach(alternative)
        else:
            message.attach(MIMEText(body, "plain"))

        return message

    def _send_message(self, message: MIMEMultipart) -> str:
        """Send the message via SMTP."""
        try:
            # Create SMTP connection
            if self.config.use_tls:
                context = ssl.create_default_context()
                server = smtplib.SMTP(self.config.host, self.config.port, timeout=self.config.timeout)
                server.starttls(context=context)
            else:
                server = smtplib.SMTP(self.config.host, self.config.port, timeout=self.config.timeout)

            # Login
            server.login(self.config.username, self.config.password)

            # Send
            recipient_list = [message["To"]]
            if "Cc" in message:
                recipient_list.extend([cc.strip() for cc in message["Cc"].split(",")])
            if "Bcc" in message:
                recipient_list.extend([bcc.strip() for bcc in message["Bcc"].split(",")])

            text = message.as_string()
            server.sendmail(self.config.from_email, recipient_list, text)
            server.quit()

            # Extract message ID from server response
            return f"smtp-{datetime.utcnow().timestamp()}"

        except Exception as e:
            logger.error(f"SMTP error: {str(e)}")
            raise