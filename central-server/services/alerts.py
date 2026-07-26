"""
Alert Service - Email & Slack Notifications
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

# Email configuration
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
SENDER_EMAIL = os.getenv('SENDER_EMAIL', 'your-email@gmail.com')
SENDER_PASSWORD = os.getenv('SENDER_PASSWORD', 'your-app-password')
ALERT_EMAIL = os.getenv('ALERT_EMAIL', 'your-email@gmail.com')

def send_device_offline_alert(device_id, device_name):
    """Send email alert when device goes offline"""
    try:
        subject = f"⚠️ Device Offline Alert: {device_name}"
        
        body = f"""
        <html>
        <body>
            <h2 style="color: #ef4444;">Device Offline Alert</h2>
            <p><strong>Device ID:</strong> {device_id}</p>
            <p><strong>Device Name:</strong> {device_name}</p>
            <p><strong>Status:</strong> <span style="color: #ef4444;">OFFLINE</span></p>
            <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <hr>
            <p>This device has not sent metrics in the last 5 minutes.</p>
            <p><em>DevOps AI Coach - Central Monitoring System</em></p>
        </body>
        </html>
        """
        
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = SENDER_EMAIL
        message["To"] = ALERT_EMAIL
        
        message.attach(MIMEText(body, "html"))
        
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, ALERT_EMAIL, message.as_string())
        
        print(f"✅ Alert email sent for {device_name}")
        return True
        
    except Exception as e:
        print(f"❌ Email alert failed: {e}")
        return False

def send_high_cpu_alert(device_id, device_name, cpu_percent):
    """Send alert for high CPU usage"""
    try:
        subject = f"⚠️ High CPU Alert: {device_name}"
        
        body = f"""
        <html>
        <body>
            <h2 style="color: #f59e0b;">High CPU Usage Alert</h2>
            <p><strong>Device:</strong> {device_name}</p>
            <p><strong>CPU Usage:</strong> <span style="color: #ef4444;">{cpu_percent:.1f}%</span></p>
            <p><strong>Threshold:</strong> 80%</p>
            <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <hr>
            <p><em>DevOps AI Coach - Automated Alert</em></p>
        </body>
        </html>
        """
        
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = SENDER_EMAIL
        message["To"] = ALERT_EMAIL
        message.attach(MIMEText(body, "html"))
        
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, ALERT_EMAIL, message.as_string())
        
        return True
    except Exception as e:
        print(f"❌ Alert failed: {e}")
        return False
