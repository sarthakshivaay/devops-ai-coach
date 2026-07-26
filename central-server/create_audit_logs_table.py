from pathlib import Path
import sys

# Add project root (devops-ai-coach-mac) to sys.path so `utils` is importable
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.db_postgres import db

SQL = """
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    user_id TEXT,
    action TEXT,
    details JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
"""

if __name__ == "__main__":
    db.execute_query(SQL)
    print("audit_logs table ensured.")
