from __future__ import annotations

import importlib
import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class MemoryRecord:
    patient_id: str
    data: dict[str, Any]
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class RedisShortTermMemory:
    def __init__(self) -> None:
        self._enabled = False
        self._client = None
        redis_url = os.getenv("REDIS_URL")

        if redis_url:
            try:
                redis_module = importlib.import_module("redis")
                self._client = redis_module.from_url(redis_url, decode_responses=True)
                self._enabled = True
            except Exception:
                self._client = None

        self._local_store: dict[str, str] = {}

    def save(self, patient_id: str, payload: dict[str, Any]) -> None:
        record = MemoryRecord(patient_id=patient_id, data=payload)
        serialized = json.dumps(asdict(record))
        key = f"patient:{patient_id}:latest"

        if self._enabled and self._client is not None:
            try:
                self._client.set(key, serialized, ex=3600)
                return
            except Exception:
                self._enabled = False

        self._local_store[key] = serialized

    def load(self, patient_id: str) -> dict[str, Any] | None:
        key = f"patient:{patient_id}:latest"

        if self._enabled and self._client is not None:
            try:
                value = self._client.get(key)
            except Exception:
                self._enabled = False
                value = self._local_store.get(key)
        else:
            value = self._local_store.get(key)

        return json.loads(value) if value else None


class PostgresLongTermStorage:
    def __init__(self) -> None:
        self._enabled = False
        self._engine = None
        database_url = os.getenv("DATABASE_URL")

        if database_url:
            try:
                sqlalchemy_module = importlib.import_module("sqlalchemy")
                self._engine = sqlalchemy_module.create_engine(database_url, future=True)
                self._enabled = True
            except Exception:
                self._engine = None

        self._local_records: list[dict[str, Any]] = []

    def persist_case(self, payload: dict[str, Any]) -> None:
        if self._enabled and self._engine is not None:
            try:
                sqlalchemy_module = importlib.import_module("sqlalchemy")
                text = sqlalchemy_module.text

                with self._engine.begin() as connection:
                    connection.execute(
                        text(
                            """
                            CREATE TABLE IF NOT EXISTS patient_cases (
                                id SERIAL PRIMARY KEY,
                                patient_id VARCHAR(64) NOT NULL,
                                payload JSONB NOT NULL,
                                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
                            )
                            """
                        )
                    )
                    connection.execute(
                        text(
                            """
                            INSERT INTO patient_cases (patient_id, payload)
                            VALUES (:patient_id, CAST(:payload AS JSONB))
                            """
                        ),
                        {
                            "patient_id": payload["patient_id"],
                            "payload": json.dumps(payload),
                        },
                    )
                return
            except Exception:
                self._enabled = False

        self._local_records.append(payload)
