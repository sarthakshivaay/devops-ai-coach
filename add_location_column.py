from utils.db_postgres import db

def main():
    print("Using DSN:", db.dsn)
    db.execute_non_query("ALTER TABLE devices ADD COLUMN IF NOT EXISTS location TEXT;")
    print("✅ location column added (or already existed).")

if __name__ == "__main__":
    main()
