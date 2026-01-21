"""
Email Skill - send emails through agents
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class EmailSkill:
    """Skill for agents to send emails"""
    
    def __init__(
        self,
        smtp_server: str,
        smtp_port: int,
        username: str,
        password: str,
        from_email: str
    ):
        """
        Initialize email skill
        
        Args:
            smtp_server: SMTP server address
            smtp_port: SMTP port
            username: SMTP username
            password: SMTP password
            from_email: Default from email address
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.from_email = from_email
    
    async def send_email(
        self,
        to: List[str],
        subject: str,
        body: str,
        html_body: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Send an email
        
        Args:
            to: List of recipient emails
            subject: Email subject
            body: Email body (plain text)
            html_body: HTML version of body
            cc: CC recipients
            bcc: BCC recipients
        
        Returns:
            Result dict with status
        """
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.from_email
            msg["To"] = ", ".join(to)
            
            if cc:
                msg["Cc"] = ", ".join(cc)
            
            # Attach plain text version
            msg.attach(MIMEText(body, "plain"))
            
            # Attach HTML version if provided
            if html_body:
                msg.attach(MIMEText(html_body, "html"))
            
            # Connect and send
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                
                all_recipients = to.copy()
                if cc:
                    all_recipients.extend(cc)
                if bcc:
                    all_recipients.extend(bcc)
                
                server.sendmail(self.from_email, all_recipients, msg.as_string())
            
            logger.info(f"Email sent to {len(to)} recipients")
            return {
                "status": "success",
                "recipients": len(to),
                "subject": subject,
            }
            
        except Exception as e:
            logger.error(f"Email sending error: {e}")
            return {
                "status": "error",
                "error": str(e),
            }
    
    async def send_notification(
        self,
        to: str,
        title: str,
        message: str,
        action_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send a notification email"""
        
        html_body = f"""
        <html>
            <body>
                <h2>{title}</h2>
                <p>{message}</p>
                {f'<a href="{action_url}">Click here for more info</a>' if action_url else ''}
            </body>
        </html>
        """
        
        return await self.send_email(
            to=[to],
            subject=title,
            body=message,
            html_body=html_body
        )
