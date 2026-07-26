"""
DevOps AI Coach - Alert Manager
Send alerts via email, Slack, Discord
"""
import smtplib
import requests
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

class AlertManager:
    """Manage alerts and notifications"""
    
    def __init__(self):
        self.email_enabled = os.getenv('ALERT_EMAIL_ENABLED', 'false').lower() == 'true'
        self.slack_webhook = os.getenv('SLACK_WEBHOOK_URL', '')
        self.discord_webhook = os.getenv('DISCORD_WEBHOOK_URL', '')
        
        # Email config
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.email_from = os.getenv('ALERT_EMAIL_FROM', '')
        self.email_to = os.getenv('ALERT_EMAIL_TO', '')
        self.email_password = os.getenv('EMAIL_PASSWORD', '')
    
    def send_anomaly_alert(self, anomaly: Dict):
        """Send alert for detected anomaly"""
        severity_emoji = {
            'critical': '🔴',
            'high': '🟠',
            'warning': '🟡',
            'medium': '🟢',
        }
        
        emoji = severity_emoji.get(anomaly.get('severity', 'medium'), '⚪')
        
        title = f"{emoji} System Anomaly Detected"
        message = f"""
Anomaly Type: {anomaly.get('anomaly_type', 'Unknown')}
Severity: {anomaly.get('severity', 'Unknown').upper()}
Description: {anomaly.get('description', 'No description')}
Value: {anomaly.get('value', 'N/A')}
Time: {anomaly.get('timestamp', datetime.now().isoformat())}

Device: {anomaly.get('device_name', 'Unknown')}
"""
        
        # Send via all enabled channels
        if self.email_enabled:
            self._send_email(title, message)
        
        if self.slack_webhook:
            self._send_slack(title, message, anomaly.get('severity', 'medium'))
        
        if self.discord_webhook:
            self._send_discord(title, message)
    
    def send_performance_alert(self, score: Dict):
        """Send alert for poor performance score"""
        if score.get('overall_score', 100) < 70:
            title = f"⚠️ Low Performance Score: {score.get('overall_score', 0)}/100"
            message = f"""
Grade: {score.get('grade', 'N/A')}

Breakdown:
  CPU: {score.get('cpu_score', 0)}/100
  Memory: {score.get('memory_score', 0)}/100
  Disk: {score.get('disk_score', 0)}/100
  Stability: {score.get('stability_score', 0)}/100

Recommendations:
{score.get('recommendations', 'No recommendations')}

Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
            
            if self.email_enabled:
                self._send_email(title, message)
            
            if self.slack_webhook:
                self._send_slack(title, message, 'warning')
    
    def send_daily_digest(self, summary: str):
        """Send daily digest report"""
        title = f"📊 Daily System Report - {datetime.now().strftime('%Y-%m-%d')}"
        
        if self.email_enabled:
            self._send_email(title, summary)
        
        if self.slack_webhook:
            self._send_slack(title, summary, 'info')
    
    def _send_email(self, subject: str, body: str):
        """Send email alert"""
        if not all([self.email_from, self.email_to, self.email_password]):
            logger.debug("Email not configured, skipping")
            return
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_from
            msg['To'] = self.email_to
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_from, self.email_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"✓ Email sent: {subject}")
        except Exception as e:
            logger.error(f"Error sending email: {e}")
    
    def _send_slack(self, title: str, message: str, severity: str = 'info'):
        """Send Slack notification"""
        if not self.slack_webhook:
            return
        
        color_map = {
            'critical': '#FF0000',
            'high': '#FF9900',
            'warning': '#FFFF00',
            'medium': '#00FF00',
            'info': '#0099FF',
        }
        
        payload = {
            "attachments": [{
                "color": color_map.get(severity, '#0099FF'),
                "title": title,
                "text": message,
                "footer": "DevOps AI Coach",
                "ts": int(datetime.now().timestamp())
            }]
        }
        
        try:
            response = requests.post(self.slack_webhook, json=payload, timeout=10)
            if response.status_code == 200:
                logger.info(f"✓ Slack notification sent: {title}")
            else:
                logger.error(f"Slack error: {response.status_code}")
        except Exception as e:
            logger.error(f"Error sending Slack notification: {e}")
    
    def _send_discord(self, title: str, message: str):
        """Send Discord notification"""
        if not self.discord_webhook:
            return
        
        payload = {
            "content": f"**{title}**\n```\n{message}\n```"
        }
        
        try:
            response = requests.post(self.discord_webhook, json=payload, timeout=10)
            if response.status_code == 204:
                logger.info(f"✓ Discord notification sent: {title}")
            else:
                logger.error(f"Discord error: {response.status_code}")
        except Exception as e:
            logger.error(f"Error sending Discord notification: {e}")
