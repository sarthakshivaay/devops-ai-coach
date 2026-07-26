import sys
sys.path.insert(0, '.')

from utils.db_postgres import db

# Check if admin can login
result = db.execute_query(
    "SELECT username, role, is_active FROM users WHERE username = 'admin' AND is_active = TRUE"
)

print("Admin user:", result)

if result:
    print("✅ Admin user exists and is active")
    print(f"   Username: {result[0]['username']}")
    print(f"   Role: {result[0]['role']}")
else:
    print("❌ Admin user not found or not active")
