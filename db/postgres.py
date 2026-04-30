from __future__ import annotations

import os
from contextlib import contextmanager
from datetime import date

import pandas as pd
import psycopg2
import psycopg2.extras

from components.config import get_secret


def _get_url() -> str:
    url = get_secret("POSTGRES_URL")
    if not url:
        raise RuntimeError("POSTGRES_URL이 설정되지 않았습니다.")
    return url


@contextmanager
def get_conn():
    conn = psycopg2.connect(_get_url())
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_tables():
    """최초 1회 테이블 생성 (존재하면 무시)."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS channels (
                    id          TEXT PRIMARY KEY,
                    name        TEXT NOT NULL,
                    is_private  BOOLEAN DEFAULT FALSE,
                    member_count INT DEFAULT 0,
                    updated_at  TIMESTAMPTZ DEFAULT NOW()
                );

                CREATE TABLE IF NOT EXISTS messages (
                    message_id   TEXT PRIMARY KEY,
                    channel_id   TEXT NOT NULL,
                    channel_name TEXT,
                    user_id      TEXT,
                    user_name    TEXT,
                    text         TEXT,
                    ts           TIMESTAMPTZ NOT NULL,
                    thread_ts    TEXT,
                    reply_count  INT DEFAULT 0,
                    fetched_at   TIMESTAMPTZ DEFAULT NOW()
                );
                CREATE INDEX IF NOT EXISTS idx_messages_channel_ts
                    ON messages (channel_id, ts);

                CREATE TABLE IF NOT EXISTS snapshots (
                    id            SERIAL PRIMARY KEY,
                    workspace_id  TEXT NOT NULL,
                    channel_ids   TEXT[],
                    date_from     DATE NOT NULL,
                    date_to       DATE NOT NULL,
                    message_count INT,
                    created_at    TIMESTAMPTZ DEFAULT NOW()
                );
            """)


# ── 저장 ──────────────────────────────────────────────────

def upsert_messages(df: pd.DataFrame):
    """메시지 DataFrame을 DB에 upsert (중복 무시)."""
    if df.empty:
        return
    rows = [
        (
            row["message_id"], row["channel_id"], row.get("channel_name", ""),
            row["user_id"], row["user_name"], row["text"],
            row["ts"], row.get("thread_ts"), int(row.get("reply_count", 0)),
        )
        for _, row in df.iterrows()
    ]
    with get_conn() as conn:
        psycopg2.extras.execute_values(
            conn.cursor(),
            """
            INSERT INTO messages
                (message_id, channel_id, channel_name, user_id, user_name,
                 text, ts, thread_ts, reply_count)
            VALUES %s
            ON CONFLICT (message_id) DO NOTHING
            """,
            rows,
        )


def upsert_channels(channels: list[dict]):
    """채널 목록 upsert."""
    if not channels:
        return
    rows = [(c["id"], c["name"], c.get("is_private", False), c.get("member_count", 0))
            for c in channels]
    with get_conn() as conn:
        psycopg2.extras.execute_values(
            conn.cursor(),
            """
            INSERT INTO channels (id, name, is_private, member_count, updated_at)
            VALUES %s
            ON CONFLICT (id) DO UPDATE
                SET name=EXCLUDED.name,
                    is_private=EXCLUDED.is_private,
                    member_count=EXCLUDED.member_count,
                    updated_at=NOW()
            """,
            rows,
        )


def record_snapshot(workspace_id: str, channel_ids: list[str],
                    date_from: date, date_to: date, message_count: int):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO snapshots
                    (workspace_id, channel_ids, date_from, date_to, message_count)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (workspace_id, channel_ids, date_from, date_to, message_count),
            )


# ── 로드 ──────────────────────────────────────────────────

def load_messages(channel_ids: list[str], date_from: date, date_to: date) -> pd.DataFrame:
    """DB에서 메시지 로드. 데이터 없으면 빈 DataFrame 반환."""
    with get_conn() as conn:
        df = pd.read_sql(
            """
            SELECT message_id, channel_id, channel_name, user_id, user_name,
                   text, ts, thread_ts, reply_count
            FROM messages
            WHERE channel_id = ANY(%s)
              AND ts >= %s AND ts < %s
            ORDER BY ts
            """,
            conn,
            params=(channel_ids, date_from, date_to),
        )
    return df


def has_snapshot(channel_ids: list[str], date_from: date, date_to: date) -> bool:
    """동일 파라미터의 스냅샷이 DB에 있는지 확인."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT 1 FROM snapshots
                WHERE channel_ids = %s
                  AND date_from = %s AND date_to = %s
                LIMIT 1
                """,
                (sorted(channel_ids), date_from, date_to),
            )
            return cur.fetchone() is not None
