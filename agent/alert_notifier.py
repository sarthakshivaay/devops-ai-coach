"""
DevOps AI Coach - Alert Notification System
Supports Email, Slack, and Discord alerts
"""

import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict, Any, Optional
import logging

from config.settings import settings

logger = logging.getLogger(__name__)


class AlertNotifier:
    """Send alerts via email, Slack, or Discord"""

    def __init__(self):
        """Initialize alert notifier with configured channels"""
        self.email_enabled = bool(settings.smtp_server and settings.alert_email)
        self.slack_enabled = bool(settings.slack_webhook_url)
        self.discord_enabled = bool(settings.discord_webhook_url)

        if self.email_enabled:
            logger.info(f"✓ Email alerts enabled: {settings.alert_email}")
        if self.slack_enabled:
            logger.info("✓ Slack alerts enabled")
        if self.discord_enabled:
            logger.info("✓ Discord alerts enabled")

    # ------------------------------------------------------------------
    # Performance-specific alert (fixes AttributeError in agent)
    # ------------------------------------------------------------------
    def send_performance_alert(self, score: float, device_name: Optional[str] = None):
        """
        Send an alert when performance score is low.
        Uses the generic send_alert() method under the hood.
        """
        if score is None:
            return

        # Only alert if performance is really bad
        threshold = 60.0
        if score >= threshold:
            return

        device_name = device_name or settings.device_name

        message = (
            f"Performance score is low: {score:.1f}/100\n\n"
            f"Device: {device_name}\n"
            "Recommended actions:\n"
            "- Check CPU, memory, and disk usage\n"
            "- Review background processes\n"
            "- Inspect latest DevOps AI Coach reports\n"
        )

        context: Dict[str, Any] = {
            "device_name": device_name,
            "score": f"{score:.1f}",
            "threshold": threshold,
        }

        # Reuse the generic alert pipeline
        self.send_alert(alert_type="warning", message=message, context=context)

    # ------------------------------------------------------------------
    # Generic alert interface
    # ------------------------------------------------------------------
    def is_enabled(self) -> bool:
        """Check if any alert channel is enabled"""
        return self.email_enabled or self.slack_enabled or self.discord_enabled

    def send_alert(self, subject: str, message: str, severity: str = "warning", context: Optional[Dict[str, Any]] = None):
        """
        Send alert to all configured channels

        Args:
            alert_type: Type of alert (e.g., "critical", "warning", "info")
            message: Alert message
            context: Additional context data
        """
        if not self.is_enabled():
            logger.warning("No alert channels configured, skipping alert")
            return

        context = context or {}

        # Send to all enabled channels
        if self.email_enabled:
            self._send_email(alert_type, message, context)

        if self.slack_enabled:
            self._send_slack(alert_type, message, context)

        if self.discord_enabled:
            self._send_discord(alert_type, message, context)

    # ------------------------------------------------------------------
    # Email
    # ------------------------------------------------------------------
    def _send_email(self, alert_type: str, message: str, context: Dict[str, Any]):
        """Send email alert"""
        try:
            emoji_map = {
                "critical": "🚨",
                "warning": "⚠️",
                "info": "ℹ️",
                "test": "🧪",
            }
            emoji = emoji_map.get(alert_type.lower(), "📧")

            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"{emoji} DevOps AI Coach - {alert_type.title()} Alert"
            msg["From"] = settings.smtp_username
            msg["To"] = settings.alert_email

            body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: #f4f4f4; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
        .alert-type {{ font-size: 24px; font-weight: bold; color: #e74c3c; }}
        .message {{ background: white; padding: 15px; border-left: 4px solid #3498db; margin: 15px 0; }}
        .context {{ background: #f9f9f9; padding: 10px; border-radius: 3px; font-family: monospace; font-size: 12px; }}
        .footer {{ margin-top: 20px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="alert-type">{emoji} {alert_type.upper()} ALERT</div>
            <div>Device: {context.get('device_name', 'Unknown')}</div>
            <div>Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
        </div>

        <div class="message">
            <h3>Alert Message:</h3>
            <p>{message}</p>
        </div>
"""
            if context:
                context_items = []
                for key, value in context.items():
                    if key != "device_name":
                        context_items.append(f"{key}: {value}")

                if context_items:
                    body += f"""
        <div class="context">
            <h4>Additional Context:</h4>
            <pre>{'<br>'.join(context_items)}</pre>
        </div>
"""

            body += """
        <div class="footer">
            <p>This is an automated alert from DevOps AI Coach v5.0</p>
            <p>To manage alert settings, update your .env configuration file.</p>
        </div>
    </div>
</body>
</html>
"""

            msg.attach(MIMEText(body, "html"))

            with smtplib.SMTP(settings.smtp_server, settings.smtp_port) as server:
                server.starttls()
                server.login(settings.smtp_username, settings.smtp_password)
                server.send_message(msg)

            logger.info(f"✓ Email notification sent: {alert_type}")

        except Exception as e:
            logger.error(f"✗ Failed to send email alert: {e}")

    # ------------------------------------------------------------------
    # Slack
    # ------------------------------------------------------------------
    def _send_slack(self, alert_type: str, message: str, context: Dict[str, Any]):
        """Send Slack alert"""
        try:
            emoji_map = {
                "critical": ":rotating_light:",
                "warning": ":warning:",
                "info": ":information_source:",
                "test": ":test_tube:",
            }
            emoji = emoji_map.get(alert_type.lower(), ":bell:")

            payload = {
                "text": f"{emoji} *{alert_type.upper()} ALERT*",
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": f"{emoji} {alert_type.upper()} Alert",
                        },
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": f"*Message:* {message}",
                        },
                    },
                    {
                        "type": "context",
                        "elements": [
                            {
                                "type": "mrkdwn",
                                "text": (
                                    f"Device: {context.get('device_name', 'Unknown')} | "
                                    f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                                ),
                            }
                        ],
                    },
                ],
            }

            response = requests.post(settings.slack_webhook_url, json=payload, timeout=10)
            response.raise_for_status()

            logger.info(f"✓ Slack notification sent: {alert_type}")

        except Exception as e:
            logger.error(f"✗ Failed to send Slack alert: {e}")

    # ------------------------------------------------------------------
    # Discord
    # ------------------------------------------------------------------
    def _send_discord(self, alert_type: str, message: str, context: Dict[str, Any]):
        """Send Discord alert"""
        try:
            emoji_map = {
                "critical": "🚨",
                "warning": "⚠️",
                "info": "ℹ️",
                "test": "🧪",
            }
            emoji = emoji_map.get(alert_type.lower(), "📧")

            color_map = {
                "critical": 15158332,  # Red
                "warning": 16776960,   # Yellow
                "info": 3447003,       # Blue
                "test": 10181046,      # Purple
            }
            color = color_map.get(alert_type.lower(), 3447003)

            payload = {
                "embeds": [
                    {
                        "title": f"{emoji} {alert_type.upper()} Alert",
                        "description": message,
                        "color": color,
                        "fields": [
                            {
                                "name": "Device",
                                "value": context.get("device_name", "Unknown"),
                                "inline": True,
                            },
                            {
                                "name": "Time",
                                "value": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                "inline": True,
                            },
                        ],
                        "footer": {
                            "text": "DevOps AI Coach v5.0",
                        },
                    }
                ]
            }

            response = requests.post(settings.discord_webhook_url, json=payload, timeout=10)
            response.raise_for_status()

            logger.info(f"✓ Discord notification sent: {alert_type}")

        except Exception as e:
            logger.error(f"✗ Failed to send Discord alert: {e}")

    def send_daily_digest(self, summary: str):
        """Stub daily digest sender used by agent; currently no-op."""
        logger.info("Daily digest requested, but send_daily_digest is not implemented with channels yet.")

