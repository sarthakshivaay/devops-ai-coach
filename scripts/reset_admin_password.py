#!/usr/bin/env python3
import sys
from pathlib import Path
from passlib.context import CryptContext

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.db_postgres import db

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)

# Hash the new password
new_password = "admin123"
password_hash = pwd_context.hash(new_password)

# Update in database
query = "UPDATE users SET password_hash = %s WHERE username = 'admin'"
db.execute_update(query, (password_hash,))

print("✅ Admin password reset to: admin123")
