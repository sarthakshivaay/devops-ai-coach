#!/usr/bin/env python3
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

load_dotenv()

from utils.db_postgres import db

print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print("📧 Loading Email Configuration to Database")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
print("")

email_settings = {
    'email_smtp_server': os.getenv('EMAIL_SMTP_SERVER', 'smtp.gmail.com'),
    'email_smtp_port': os.getenv('EMAIL_SMTP_PORT', '587'),
    'email_smtp_user': os.getenv('EMAIL_SMTP_USER', ''),
    'email_smtp_password': os.getenv('EMAIL_SMTP_PASSWORD', ''),
    'email_from_address': os.getenv('EMAIL_FROM_ADDRESS', ''),
    'email_from_name': os.getenv('EMAIL_FROM_NAME', 'DevOps AI Coach'),
    'email_enable_ssl': os.getenv('EMAIL_ENABLE_SSL', 'true')
}

if email_settings['email_smtp_user'] and email_settings['email_smtp_password']:
    print(f"✅ Email User: {email_settings['email_smtp_user']}")
    print(f"✅ SMTP Server: {email_settings['email_smtp_server']}")
    print(f"✅ SMTP Port: {email_settings['email_smtp_port']}")
    print("")
    
    email_settings['email_configured'] = 'true'
    
    for key, value in email_settings.items():
        query = """
        INSERT INTO system_settings (setting_key, setting_value, updated_at)
        VALUES (%s, %s, NOW())
        ON CONFLICT (setting_key) 
        DO UPDATE SET setting_value = EXCLUDED.setting_value, updated_at = NOW()
        """
        db.execute_update(query, (key, value))
    
    print("✅ Email configuration saved to database!")
    print("")
    print("You can now use email notifications! 📧")
else:
    print("❌ Email credentials not found in .env")
    print("Please edit .env file with your email details")

print("")
print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
