from __future__ import annotations

import streamlit as st

from agents.slack_fetcher import fetch
from agents.graph_analyzer import analyze
from agents.insight_writer import write
from components.config import get_secret
import db.redis_cache as redis_cache
import db.postgres as postgres


def _pg_enabled() -> bool:
    return bool(get_secret("POSTGRES_URL"))


def _redis_enabled() -> bool:
    return bool(get_secret("REDIS_URL"))


def run(params: dict, status=None) -> dict:
    """
    params:
        workspace_id  : str
        channel_ids   : list[str]
        date_from     : date
        date_to       : date
        refresh_cache : bool
    status: st.status 컨텍스트 (진행 상황 표시용, 없으면 생략)
    """
    def _log(msg: str):
        if status:
            status.write(msg)

    refresh = params.get("refresh_cache", False)

    # 1. 세션 캐시 (같은 파라미터라면 즉시 반환)
    if not refresh and _is_cache_valid(params):
        _log("⚡ 세션 캐시 히트 — 재사용합니다.")
        return st.session_state["analysis_result"]

    # 2. Redis 캐시 확인
    if not refresh and _redis_enabled():
        cached = redis_cache.get(params)
        if cached is not None:
            _log("⚡ Redis 캐시 히트 — 분석 결과를 불러옵니다.")
            st.session_state["analysis_result"] = cached
            st.session_state["analysis_params"] = params
            return cached

    # 3. PostgreSQL 스냅샷 확인 → 있으면 DB에서 메시지 로드
    channel_ids = params["channel_ids"]
    date_from   = params["date_from"]
    date_to     = params["date_to"]

    messages_df = None
    from_db = False
    if _pg_enabled():
        try:
            if not refresh and postgres.has_snapshot(channel_ids, date_from, date_to):
                _log("🗄️ DB 스냅샷 발견 — DB에서 메시지를 불러옵니다.")
                messages_df = postgres.load_messages(channel_ids, date_from, date_to)
                if not messages_df.empty:
                    from_db = True
        except Exception as e:
            _log(f"⚠️ DB 조회 실패 ({e}) — Slack API로 수집합니다.")

    # 4. Slack API 수집
    if messages_df is None or messages_df.empty:
        _log("📡 Slack 메시지 수집 중...")
        messages_df = fetch(params)
        _log(f"✅ 메시지 {len(messages_df):,}건 수집 완료")

        # 4a. PostgreSQL에 저장
        if _pg_enabled():
            try:
                postgres.upsert_messages(messages_df)
                postgres.record_snapshot(
                    workspace_id=params.get("workspace_id", ""),
                    channel_ids=channel_ids,
                    date_from=date_from,
                    date_to=date_to,
                    message_count=len(messages_df),
                )
                _log("💾 DB 저장 완료")
            except Exception as e:
                _log(f"⚠️ DB 저장 실패 ({e}) — 계속 진행합니다.")
    else:
        _log(f"✅ DB에서 메시지 {len(messages_df):,}건 로드 완료")

    # 5. 그래프 분석
    _log("🔍 네트워크 그래프 분석 중...")
    analysis = analyze(messages_df)
    _log(f"✅ 사용자 {analysis['graph'].number_of_nodes()}명, "
         f"연결 {analysis['graph'].number_of_edges()}쌍 분석 완료")

    # 6. 인사이트 생성
    _log("💡 인사이트 생성 중...")
    insights = write(
        graph=analysis["graph"],
        stats=analysis["stats"],
        clusters=analysis["clusters"],
    )
    _log(f"✅ 인사이트 {len(insights)}개 생성 완료")

    result = {
        "messages_df": messages_df,
        "graph":       analysis["graph"],
        "clusters":    analysis["clusters"],
        "stats":       analysis["stats"],
        "insights":    insights,
    }

    # 7. Redis 캐시 저장
    if _redis_enabled():
        try:
            redis_cache.set(params, result)
            _log("🔴 Redis 캐시 저장 완료")
        except Exception as e:
            _log(f"⚠️ Redis 저장 실패 ({e})")

    st.session_state["analysis_result"] = result
    st.session_state["analysis_params"] = params

    return result


def _is_cache_valid(params: dict) -> bool:
    cached_params = st.session_state.get("analysis_params")
    if cached_params is None:
        return False
    return cached_params == params
