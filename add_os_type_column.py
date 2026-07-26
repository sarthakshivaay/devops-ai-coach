from utils.db_postgres import db

def main():
    print("Using DSN:", db.dsn)
    db.execute_non_query("ALTER TABLE devices ADD COLUMN IF NOT EXISTS os_type TEXT;")
    print("✅ os_type column added (or already existed).")

if __name__ == "__main__":
    main()
