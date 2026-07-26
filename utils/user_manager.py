"""
User management utilities - BCRYPT VERSION + Registration helpers (dict rows)
"""

from utils.db_postgres import db
import bcrypt


class UserManager:
    @staticmethod
    def hash_password(password: str) -> str:
        return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    @staticmethod
    def verify_password(password: str, hash_from_db: str) -> bool:
        try:
            if hash_from_db.startswith("$2b$"):
                return bcrypt.checkpw(password.encode(), hash_from_db.encode())
            import hashlib
            sha256_hash = hashlib.sha256(password.encode()).hexdigest()
            return sha256_hash == hash_from_db
        except Exception as e:
            print(f"Password verification error: {e}")
            return False

    @staticmethod
    def verify_user(username: str, password: str) -> dict:
        try:
            query = """
                SELECT user_id, username, password_hash, role, is_active, email
                FROM users
                WHERE username = %s AND is_active = TRUE
            """
            result = db.execute_query(query, (username,))
            if result:
                user = result[0]
                if UserManager.verify_password(password, user["password_hash"]):
                    return {
                        "user_id": user["user_id"],
                        "username": user["username"],
                        "role": user["role"],
                        "is_active": user["is_active"],
                        "email": user.get("email"),
                    }
            return None
        except Exception as e:
            print(f"❌ Login verification error: {e}")
            return None

    @staticmethod
    def get_user_by_username(username: str):
        try:
            query = """
                SELECT user_id, username, role, is_active, email, created_at
                FROM users
                WHERE username = %s
            """
            result = db.execute_query(query, (username,))
            return result[0] if result else None
        except Exception as e:
            print(f"❌ Get user error: {e}")
            return None

    @staticmethod
    def get_user_by_email(email: str):
        try:
            query = """
                SELECT user_id, username, role, is_active, email, created_at
                FROM users
                WHERE email = %s
            """
            result = db.execute_query(query, (email,))
            return result[0] if result else None
        except Exception as e:
            print(f"❌ Get user by email error: {e}")
            return None

    @staticmethod
    def get_all_users():
        try:
            query = """
                SELECT user_id, username, role, is_active, email, created_at
                FROM users
                ORDER BY user_id
            """
            return db.execute_query(query)
        except Exception as e:
            print(f"❌ Get users error: {e}")
            return []

    @staticmethod
    def create_user(username: str, password: str, role: str = "operator", email: str = None) -> bool:
        """
        Create a new user.
        Email is required and must be unique (DB enforces NOT NULL + UNIQUE).
        """
        try:
            if not email:
                raise ValueError("Email is required")

            # Optional: pre-check duplicate email to give nicer message
            existing = UserManager.get_user_by_email(email)
            if existing:
                raise ValueError("Email already in use")

            password_hash = UserManager.hash_password(password)
            query = """
                INSERT INTO users (username, password_hash, role, is_active, email, created_at)
                VALUES (%s, %s, %s, TRUE, %s, NOW())
            """
            db.execute_query(query, (username, password_hash, role, email))
            return True
        except Exception as e:
            print(f"❌ Create user error: {e}")
            return False

    @staticmethod
    def update_user_role(username: str, new_role: str) -> bool:
        try:
            query = "UPDATE users SET role = %s WHERE username = %s"
            db.execute_query(query, (new_role, username))
            return True
        except Exception as e:
            print(f"❌ Update user error: {e}")
            return False

    @staticmethod
    def deactivate_user(username: str) -> bool:
        try:
            if username == "admin":
                return False
            query = "UPDATE users SET is_active = FALSE WHERE username = %s"
            db.execute_query(query, (username,))
            return True
        except Exception as e:
            print(f"❌ Deactivate user error: {e}")
            return False

    @staticmethod
    def delete_user(username: str) -> bool:
        try:
            if username == "admin":
                return False
            query = "DELETE FROM users WHERE username = %s"
            db.execute_query(query, (username,))
            return True
        except Exception as e:
            print(f"❌ Delete user error: {e}")
            return False

    @staticmethod
    def get_audit_logs(hours: int = 24, limit: int = 100):
        try:
            if not db.table_exists("audit_logs"):
                print("⚠️ audit_logs table does not exist yet")
                return []

            query = f"""
                SELECT 
                    al.audit_id,
                    al.user_id,
                    u.username,
                    al.action,
                    al.resource_type,
                    al.resource_id,
                    al.created_at
                FROM audit_logs al
                LEFT JOIN users u ON al.user_id = u.user_id
                WHERE al.created_at >= NOW() - INTERVAL '{hours} hours'
                ORDER BY al.created_at DESC
                LIMIT %s
            """
            return db.execute_query(query, (limit,))
        except Exception as e:
            print(f"⚠️ Audit logs error (non-critical): {e}")
            return []
