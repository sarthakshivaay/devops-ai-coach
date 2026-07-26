import os
import json
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

import redis
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://:change_me_redis_password@localhost:6379/0")
SESSION_TIMEOUT_MINUTES = int(os.getenv("SESSION_TIMEOUT_MINUTES", "30"))


class SessionManager:
    def __init__(self):
        self.client = redis.from_url(REDIS_URL)

    def create_session(self, user_id: int, data: Dict[str, Any]) -> str:
        session_id = str(uuid.uuid4())
        key = f"session:{session_id}"
        payload = {
            "user_id": user_id,
            "data": data,
            "created_at": datetime.utcnow().isoformat()
        }
        self.client.setex(
            key,
            timedelta(minutes=SESSION_TIMEOUT_MINUTES),
            json.dumps(payload)
        )
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        key = f"session:{session_id}"
        raw = self.client.get(key)
        if not raw:
            return None
        try:
            return json.loads(raw.decode("utf-8"))
        except Exception:
            return None

    def refresh_session(self, session_id: str) -> None:
        key = f"session:{session_id}"
        raw = self.client.get(key)
        if raw:
            self.client.setex(
                key,
                timedelta(minutes=SESSION_TIMEOUT_MINUTES),
                raw
            )

    def delete_session(self, session_id: str) -> None:
        key = f"session:{session_id}"
        self.client.delete(key)
