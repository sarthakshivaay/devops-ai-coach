from sqlalchemy import text
from config.database import engine
from auth.password_hasher import PasswordHasher

def main():
    username = input("Username to reset (default: admin): ").strip() or "admin"
    password = input("New password (visible): ")
    confirm = input("Confirm password (visible): ")

    if password != confirm:
        print("Passwords do not match.")
        return

    ok, msg = PasswordHasher.check_password_strength(password)
    if not ok:
        print("Weak password:", msg)
        return

    password_hash = PasswordHasher.hash_password(password)

    with engine.begin() as conn:
        result = conn.execute(
            text("UPDATE users SET password_hash = :p WHERE username = :u"),
            {"p": password_hash, "u": username},
        )
        if result.rowcount == 0:
            print("No such user.")
        else:
            print("✅ Password updated for", username)

if __name__ == "__main__":
    main()
