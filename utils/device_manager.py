from typing import List, Optional, Dict, Any
from sqlalchemy import text
from config.database import engine


def list_devices() -> List[Dict[str, Any]]:
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                """
                SELECT device_id, device_name, hostname, ip_address,
                       device_type, platform, status, last_heartbeat,
                       is_active, tags, created_at, updated_at
                FROM devices
                ORDER BY device_id DESC
                """
            )
        ).mappings().all()
    return [dict(r) for r in rows]


def get_device(device_id: int) -> Optional[Dict[str, Any]]:
    with engine.connect() as conn:
        row = conn.execute(
            text(
                """
                SELECT device_id, device_name, hostname, ip_address,
                       device_type, platform, status, last_heartbeat,
                       is_active, tags, created_at, updated_at
                FROM devices
                WHERE device_id = :id
                """
            ),
            {"id": device_id},
        ).mappings().first()
    return dict(row) if row else None


def create_device(data: Dict[str, Any]) -> int:
    with engine.begin() as conn:
        res = conn.execute(
            text(
                """
                INSERT INTO devices
                    (device_name, hostname, ip_address, device_type,
                     platform, status, is_active, tags)
                VALUES
                    (:device_name, :hostname, :ip_address, :device_type,
                     :platform, :status, :is_active, :tags)
                RETURNING device_id
                """
            ),
            data,
        )
        device_id = res.scalar()
    return device_id


def update_device(device_id: int, data: Dict[str, Any]) -> None:
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                UPDATE devices
                SET device_name = :device_name,
                    hostname    = :hostname,
                    ip_address  = :ip_address,
                    device_type = :device_type,
                    platform    = :platform,
                    status      = :status,
                    is_active   = :is_active,
                    tags        = :tags,
                    updated_at  = CURRENT_TIMESTAMP
                WHERE device_id = :id
                """
            ),
            {**data, "id": device_id},
        )


def delete_device(device_id: int) -> None:
    with engine.begin() as conn:
        conn.execute(
            text("DELETE FROM devices WHERE device_id = :id"),
            {"id": device_id},
        )
