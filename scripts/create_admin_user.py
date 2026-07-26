import getpass
from sqlalchemy import text
from config.database import engine
from auth.password_hasher import PasswordHasher

def main():
    username = input("Admin username: ").strip()
    email = input("Admin email: ").strip()
    password = getpass.getpass("Admin password: ")

    ok, msg = PasswordHasher.check_password_strength(password)
    if not ok:
        print("Weak password:", msg)
        return

    password_hash = PasswordHasher.hash_password(password)

    with engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO users (username, email, password_hash, role) "
                "VALUES (:u, :e, :p, 'admin')"
            ),
            {"u": username, "e": email, "p": password_hash},
        )
    print("✅ Admin user created")

if __name__ == "__main__":
    main()
