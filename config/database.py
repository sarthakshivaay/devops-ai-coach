import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://devops_user:change_me_secure_password@localhost:5432/devops_ai_coach"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Compatibility for existing agent/server code
def init_database():
    """
    Backwards-compatible stub for old init_database() usage.
    For now, it just checks the connection and returns the engine.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ Database connection OK (init_database)")
    except Exception as e:
        print(f"❌ Database connection failed in init_database: {e}")
        raise
    return engine
