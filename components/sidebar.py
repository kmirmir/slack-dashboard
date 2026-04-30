from __future__ import annotations

import os
from datetime import date, timedelta

import streamlit as st

from components.config import get_secret


@st.cache_data(ttl=300, show_spinner=False)
def _load_channels() -> tuple[list[dict], str]:
    token = get_secret("SLACK_BOT_TOKEN")
    if not token:
        return [], "SLACK_BOT_TOKEN이 설정되지 않았습니다."
    try:
        from agents.slack_fetcher import get_channels
        workspace_id = get_secret("SLACK_WORKSPACE_ID")
        channels = get_channels(workspace_id)
        return channels, ""
    except Exception as e:
        return [], str(e)


def _clear_channel_cache():
    _load_channels.clear()


def _fmt_id(ch_id: str, id_to_ch: dict) -> str:
    ch = id_to_ch.get(ch_id, {})
    prefix = "🔒" if ch.get("is_private") else "#"
    return f"{prefix}{ch.get('name', ch_id)}  ({ch.get('member_count', 0)}명)"


def render_sidebar() -> dict | None:
    with st.sidebar:
        st.header("분석 설정")

        # ── 기간 ──────────────────────────────────────────
        st.subheader("📅 기간")
        date_from = st.date_input("시작일", value=date.today() - timedelta(days=30))
        date_to   = st.date_input("종료일", value=date.today())
        if date_from > date_to:
            st.error("시작일이 종료일보다 늦습니다.")
            return None

        # ── 채널 ──────────────────────────────────────────
        st.subheader("📢 채널")

        _, col_btn = st.columns([3, 1])
        with col_btn:
            if st.button("🔄", help="채널 목록 새로고침"):
                _clear_channel_cache()
                st.session_state.ch_picker_v = st.session_state.get("ch_picker_v", 0) + 1
                st.rerun()

        st.info(
            "**# Public 채널** — 검색으로 바로 추가 가능\n\n"
            "**🔒 Private 채널** — Slack에서 `/invite @slack_relation` 후 검색 가능"
        )

        with st.spinner("채널 목록 불러오는 중..."):
            channels, error = _load_channels()

        # session_state 초기화
        if "selected_ch_ids" not in st.session_state:
            st.session_state.selected_ch_ids = []

        id_to_ch = {c["id"]: c for c in channels}

        if error:
            st.error(f"채널 로드 실패: {error}")
            channel_input = st.text_input("채널 ID (쉼표 구분)", placeholder="C01234, C05678")
            channel_ids = [c.strip() for c in channel_input.split(",") if c.strip()]

        elif not channels:
            st.warning("조회된 채널이 없습니다.")
            st.caption("필요 권한: `channels:read`, `groups:read`")
            channel_ids = []

        else:
            # ── 검색 (자동완성 multiselect) ───────────────
            # 이미 선택된 채널은 목록에서 제외 → 검색/추가 전용
            already = set(st.session_state.selected_ch_ids)
            available_ids = [c["id"] for c in channels if c["id"] not in already]

            # key 버전을 바꾸면 위젯이 새로 생성돼 선택값이 초기화됨
            if "ch_picker_v" not in st.session_state:
                st.session_state.ch_picker_v = 0

            def _on_pick():
                key = f"ch_picker_{st.session_state.ch_picker_v}"
                for ch_id in st.session_state.get(key, []):
                    if ch_id not in st.session_state.selected_ch_ids:
                        st.session_state.selected_ch_ids.append(ch_id)
                # 다음 렌더에서 새 key로 위젯 재생성 → 선택값 초기화
                st.session_state.ch_picker_v += 1

            picker_key = f"ch_picker_{st.session_state.ch_picker_v}"
            st.multiselect(
                "🔍 채널 검색",
                options=available_ids,
                format_func=lambda ch_id: _fmt_id(ch_id, id_to_ch),
                placeholder="채널명을 입력해 검색하세요",
                key=picker_key,
                on_change=_on_pick,
            )

            st.divider()

            # ── 선택된 채널 ───────────────────────────────
            selected = st.session_state.selected_ch_ids
            if selected:
                col_title, col_clear = st.columns([3, 1])
                with col_title:
                    st.markdown(f"**선택된 채널 ({len(selected)}개)**")
                with col_clear:
                    if st.button("전체 해제", use_container_width=True):
                        st.session_state.selected_ch_ids = []
                        st.rerun()

                with st.container(height=min(44 * len(selected) + 16, 200), border=True):
                    for ch_id in list(selected):
                        col_name, col_rm = st.columns([5, 1])
                        with col_name:
                            st.caption(_fmt_id(ch_id, id_to_ch))
                        with col_rm:
                            if st.button("✕", key=f"rm_{ch_id}"):
                                st.session_state.selected_ch_ids.remove(ch_id)
                                st.rerun()
            else:
                st.warning("분석할 채널을 1개 이상 선택해주세요.")

            channel_ids = st.session_state.selected_ch_ids

        # ── 옵션 ──────────────────────────────────────────
        st.subheader("⚙️ 옵션")
        refresh = st.checkbox("캐시 무시하고 재수집", value=False)

        st.divider()

        if st.button("🚀 분석 실행", type="primary", use_container_width=True):
            workspace_id = get_secret("SLACK_WORKSPACE_ID")
            if not workspace_id:
                st.error("SLACK_WORKSPACE_ID가 설정되지 않았습니다.")
                return None
            if not channel_ids:
                st.error("분석할 채널을 1개 이상 선택해주세요.")
                return None
            return {
                "workspace_id": workspace_id,
                "channel_ids": list(channel_ids),
                "date_from": date_from,
                "date_to": date_to,
                "refresh_cache": refresh,
            }

        if "analysis_params" in st.session_state:
            p = st.session_state["analysis_params"]
            st.caption(f"마지막 분석: {p['date_from']} ~ {p['date_to']}")

        # ── 인프라 상태 ────────────────────────────────────
        st.divider()
        st.subheader("🔌 인프라 상태")
        _render_infra_status()

    return None


def _render_infra_status():
    """Redis / PostgreSQL 연결 상태 표시 + 캐시 삭제 버튼."""
    import db.redis_cache as redis_cache
    import db.postgres as postgres

    # Redis
    redis_ok = redis_cache.ping()
    r_icon   = "🟢" if redis_ok else "🔴"
    st.markdown(f"{r_icon} **Redis** {'연결됨' if redis_ok else '연결 안됨'}")

    # PostgreSQL
    try:
        with postgres.get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
        pg_ok = True
    except Exception:
        pg_ok = False
    pg_icon = "🟢" if pg_ok else "🔴"
    st.markdown(f"{pg_icon} **PostgreSQL** {'연결됨' if pg_ok else '연결 안됨'}")

    # 캐시 삭제
    if redis_ok and "analysis_params" in st.session_state:
        if st.button("🗑️ Redis 캐시 삭제", use_container_width=True):
            redis_cache.delete(st.session_state["analysis_params"])
            st.success("캐시가 삭제되었습니다.")
            st.rerun()
