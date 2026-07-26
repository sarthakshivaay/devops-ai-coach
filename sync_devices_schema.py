from utils.db_postgres import db

def main():
    print("Using DSN:", db.dsn)

    statements = [
        "ALTER TABLE devices ADD COLUMN IF NOT EXISTS location TEXT;",
        "ALTER TABLE devices ADD COLUMN IF NOT EXISTS os_type TEXT;",
        "ALTER TABLE devices ADD COLUMN IF NOT EXISTS description TEXT;",
        "ALTER TABLE devices ADD COLUMN IF NOT EXISTS owner TEXT;"
    ]

    for sql in statements:
        print(f"Running: {sql}")
        db.execute_non_query(sql)

    print("✅ devices table synced with expected columns (location, os_type, description, owner).")

if __name__ == "__main__":
    main()
