"""
Email Notification System
Supports SMTP email sending for alerts and reports
"""

import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Optional, List
from pathlib import Path
import sys
import os
import ssl

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.db_postgres import db

logger = logging.getLogger(__name__)

class EmailNotifier:
    def __init__(self):
        self.settings = self.load_settings()
    
    def load_settings(self):
        """Load email settings from database or environment"""
        try:
            query = """
            SELECT setting_key, setting_value 
            FROM system_settings 
            WHERE setting_key LIKE 'email_%'
            """
            results = db.execute_query(query)
            
            settings = {}
            if results:
                for row in results:
                    settings[row['setting_key']] = row['setting_value']
            
            # Fallback to environment variables if no DB settings
            if not settings or not settings.get('email_smtp_user'):
                settings = {
                    'email_smtp_server': os.getenv('EMAIL_SMTP_SERVER', 'smtp.gmail.com'),
                    'email_smtp_port': os.getenv('EMAIL_SMTP_PORT', '587'),
                    'email_smtp_user': os.getenv('EMAIL_SMTP_USER', ''),
                    'email_smtp_password': os.getenv('EMAIL_SMTP_PASSWORD', ''),
                    'email_from_address': os.getenv('EMAIL_FROM_ADDRESS', ''),
                    'email_from_name': os.getenv('EMAIL_FROM_NAME', 'DevOps AI Coach'),
                    'email_enable_ssl': os.getenv('EMAIL_ENABLE_SSL', 'true'),
                    'email_configured': 'false'
                }
            
            return settings
        except Exception as e:
            logger.error(f"Error loading email settings: {e}")
            return {}
    
    def save_settings(self, smtp_server: str, smtp_port: int, smtp_user: str, 
                     smtp_password: str, from_email: str, from_name: str,
                     enable_ssl: bool = True):
        """Save email settings to database"""
        try:
            settings = {
                'email_smtp_server': smtp_server,
                'email_smtp_port': str(smtp_port),
                'email_smtp_user': smtp_user,
                'email_smtp_password': smtp_password,
                'email_from_address': from_email,
                'email_from_name': from_name,
                'email_enable_ssl': str(enable_ssl),
                'email_configured': 'true'
            }
            
            for key, value in settings.items():
                query = """
                INSERT INTO system_settings (setting_key, setting_value, updated_at)
                VALUES (%s, %s, NOW())
                ON CONFLICT (setting_key) 
                DO UPDATE SET setting_value = EXCLUDED.setting_value, updated_at = NOW()
                """
                db.execute_update(query, (key, value))
            
            self.settings = settings
            logger.info("Email settings saved successfully")
            return True
        except Exception as e:
            logger.error(f"Error saving email settings: {e}")
            return False
    
    def is_configured(self) -> bool:
        """Check if email is configured"""
        return (self.settings.get('email_configured') == 'true' or
                (self.settings.get('email_smtp_user') and 
                 self.settings.get('email_smtp_password')))
    
    def send_test_email(self, to_email: str) -> tuple:
        """Send a test email"""
        if not self.is_configured():
            return False, "Email not configured. Please configure SMTP settings first."
        
        subject = "DevOps AI Coach - Test Email ✅"
        body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h2 style="color: #2c3e50;">Test Email Successful! ✅</h2>
            <p>Your email notification system is working correctly.</p>
            <hr style="border: 1px solid #ecf0f1;">
            <p style="color: #7f8c8d; font-size: 12px;">
                Sent from DevOps AI Coach<br>
                {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </p>
        </body>
        </html>
        """
        
        return self._send_email(to_email, subject, body)
    
    def send_alert_email(self, alert_id: int, to_emails: List[str]) -> tuple:
        """Send email for a specific alert"""
        if not self.is_configured():
            return False, "Email not configured"
        
        try:
            query = """
            SELECT alert_id, severity, title, message, metric_type, detected_at
            FROM alerts
            WHERE alert_id = %s
            """
            alert = db.execute_query(query, (alert_id,))
            
            if not alert or len(alert) == 0:
                return False, "Alert not found"
            
            a = alert[0]
            severity_colors = {
                'critical': '#e74c3c',
                'high': '#e67e22',
                'warning': '#f39c12',
                'info': '#3498db'
            }
            color = severity_colors.get(a['severity'], '#95a5a6')
            
            subject = f"🚨 ALERT: {a['title']}"
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; padding: 20px; background-color: #f5f5f5;">
                <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px;">
                    <div style="background-color: {color}; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
                        <h2 style="color: white; margin: 0;">⚠️ Alert Triggered</h2>
                    </div>
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="padding: 10px; font-weight: bold;">Severity:</td>
                            <td style="padding: 10px; color: {color}; font-weight: bold;">{a['severity'].upper()}</td>
                        </tr>
                        <tr>
                            <td style="padding: 10px; font-weight: bold;">Title:</td>
                            <td style="padding: 10px;">{a['title']}</td>
                        </tr>
                        <tr>
                            <td style="padding: 10px; font-weight: bold;">Message:</td>
                            <td style="padding: 10px;">{a['message']}</td>
                        </tr>
                    </table>
                </div>
            </body>
            </html>
            """
            
            for email in to_emails:
                success, message = self._send_email(email, subject, body)
                if not success:
                    return False, f"Failed to send to {email}: {message}"
            
            return True, f"Alert email sent to {len(to_emails)} recipients"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def send_daily_digest(self, to_emails: List[str]) -> tuple:
        """Send daily digest email"""
        if not self.is_configured():
            return False, "Email not configured"
        
        try:
            stats_query = """
            SELECT 
                COUNT(*) as total_alerts,
                COUNT(*) FILTER (WHERE severity = 'critical') as critical,
                COUNT(*) FILTER (WHERE severity = 'warning') as warning
            FROM alerts
            WHERE detected_at >= NOW() - INTERVAL '24 hours'
            """
            stats = db.execute_query(stats_query)
            
            if not stats:
                return False, "Failed to get statistics"
            
            s = stats[0]
            
            subject = f"📊 Daily Digest - {datetime.now().strftime('%Y-%m-%d')}"
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2>📊 Daily System Report</h2>
                <p>Total Alerts: {s['total_alerts']}</p>
                <p>Critical: {s['critical']}</p>
                <p>Warnings: {s['warning']}</p>
            </body>
            </html>
            """
            
            for email in to_emails:
                success, message = self._send_email(email, subject, body)
                if not success:
                    return False, f"Failed: {message}"
            
            return True, f"Digest sent to {len(to_emails)} recipients"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def _send_email(self, to_email: str, subject: str, html_body: str) -> tuple:
        """Internal method to send email via SMTP with proper TLS"""
        try:
            smtp_server = self.settings.get('email_smtp_server')
            smtp_port = int(self.settings.get('email_smtp_port', 587))
            smtp_user = self.settings.get('email_smtp_user')
            smtp_password = self.settings.get('email_smtp_password')
            from_email = self.settings.get('email_from_address', smtp_user)
            from_name = self.settings.get('email_from_name', 'DevOps AI Coach')
            
            if not all([smtp_server, smtp_user, smtp_password]):
                return False, "Missing SMTP configuration"
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{from_name} <{from_email}>"
            msg['To'] = to_email
            
            # Attach HTML
            html_part = MIMEText(html_body, 'html')
            msg.attach(html_part)
            
            # Create secure SSL context
            context = ssl.create_default_context()
            
            # Connect with STARTTLS (Gmail standard)
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.ehlo()  # Identify ourselves
            server.starttls(context=context)  # Secure the connection
            server.ehlo()  # Re-identify after TLS
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email sent successfully to {to_email}")
            return True, "Email sent successfully ✅"
            
        except smtplib.SMTPAuthenticationError as e:
            error_msg = f"Authentication failed. Check your email/password. Error: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
        except smtplib.SMTPException as e:
            error_msg = f"SMTP error: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            error_msg = f"Failed to send email: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

# Singleton instance
email_notifier = EmailNotifier()
