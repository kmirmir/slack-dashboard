from __future__ import annotations

import hashlib
import json
import os
import pickle
from datetime import date

import redis

from components.config import get_secret


def _get_client() -> redis.Redis:
    url = get_secret("REDIS_URL", "redis://localhost:6379/0")
    return redis.Redis.from_url(url, decode_responses=False)


def _make_key(params: dict) -> str:
    """params dict → 고유 캐시 키."""
    stable = {
        "workspace_id": params.get("workspace_id", ""),
        "channel_ids":  sorted(params.get("channel_ids", [])),
        "date_from":    str(params.get("date_from", "")),
        "date_to":      str(params.get("date_to", "")),
    }
    digest = hashlib.md5(json.dumps(stable, sort_keys=True).encode()).hexdigest()
    return f"slack_dashboard:analysis:{digest}"


def get(params: dict) -> dict | None:
    """캐시 히트 시 분석 결과 반환, 미스 시 None."""
    try:
        client = _get_client()
        data = client.get(_make_key(params))
        if data:
            return pickle.loads(data)
    except Exception:
        pass
    return None


def set(params: dict, result: dict, ttl_seconds: int = 3600):
    """분석 결과를 Redis에 저장 (기본 TTL 1시간)."""
    try:
        # messages_df는 직렬화 크기가 크므로 제외하고 저장
        cache_data = {k: v for k, v in result.items() if k != "messages_df"}
        client = _get_client()
        client.setex(_make_key(params), ttl_seconds, pickle.dumps(cache_data))
    except Exception:
        pass  # Redis 실패해도 앱 동작에 영향 없음


def delete(params: dict):
    try:
        _get_client().delete(_make_key(params))
    except Exception:
        pass


def ping() -> bool:
    """Redis 연결 상태 확인."""
    try:
        return _get_client().ping()
    except Exception:
        return False
