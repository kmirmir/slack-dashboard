from __future__ import annotations

import os
import time
from datetime import date, datetime

import pandas as pd
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError


def fetch(params: dict) -> pd.DataFrame:
    """Slack 메시지 수집 후 정규화된 DataFrame 반환"""
    client = _get_client()
    channel_ids = params.get("channel_ids") or []
    if not channel_ids:
        raise ValueError("분석할 채널을 1개 이상 선택해야 합니다.")
    oldest = _to_ts(params["date_from"])
    latest = _to_ts(params["date_to"])

    rows = []
    errors = []
    users = get_users(params["workspace_id"])

    # 채널 이름 매핑
    try:
        ch_name_map = {c["id"]: c["name"] for c in get_channels(params["workspace_id"])}
    except Exception:
        ch_name_map = {}

    for ch_id in channel_ids:
        ch_name = ch_name_map.get(ch_id, ch_id)
        ch_rows, err = _fetch_channel(client, ch_id, oldest, latest, users, ch_name)
        rows.extend(ch_rows)
        if err:
            errors.append(err)

    if not rows:
        error_detail = "\n".join(errors) if errors else "해당 기간에 메시지가 없습니다."
        raise RuntimeError(f"메시지를 가져오지 못했습니다.\n{error_detail}")

    if errors:
        import warnings
        warnings.warn(f"일부 채널 수집 실패 (나머지는 정상): {errors}")

    df = pd.DataFrame(rows)
    df["ts"] = pd.to_datetime(df["ts"], unit="s")
    return df


def get_channels(workspace_id: str) -> list[dict]:
    client = _get_client()
    result = []

    # public 채널: 전체 목록 조회 가능
    result.extend(_list_channels(client, "public_channel"))

    # private 채널: 봇이 초대된 것만 조회됨
    try:
        result.extend(_list_channels(client, "private_channel"))
    except SlackApiError:
        pass

    seen = set()
    unique = []
    for c in result:
        if c["id"] not in seen:
            seen.add(c["id"])
            unique.append(c)

    return sorted(unique, key=lambda c: c["name"])


def _list_channels(client: WebClient, channel_type: str) -> list[dict]:
    channels, cursor = [], None
    while True:
        resp = client.conversations_list(cursor=cursor, limit=200, types=channel_type)
        channels.extend(resp["channels"])
        cursor = resp.get("response_metadata", {}).get("next_cursor")
        if not cursor:
            break
        time.sleep(1.2)
    return [{"id": c["id"], "name": c["name"], "member_count": c.get("num_members", 0), "is_private": c.get("is_private", False)} for c in channels]


def get_users(workspace_id: str) -> dict[str, str]:
    client = _get_client()
    users, cursor = {}, None
    while True:
        resp = client.users_list(cursor=cursor, limit=200)
        for u in resp["members"]:
            if not u.get("is_bot") and not u.get("deleted"):
                users[u["id"]] = u.get("real_name") or u.get("name", u["id"])
        cursor = resp.get("response_metadata", {}).get("next_cursor")
        if not cursor:
            break
        time.sleep(1.2)
    return users


def _get_client() -> WebClient:
    token = os.environ["SLACK_BOT_TOKEN"]
    return WebClient(token=token)


def _get_all_channel_ids(client: WebClient) -> list[str]:
    resp = client.conversations_list(types="public_channel", limit=200)
    return [c["id"] for c in resp["channels"]]


def _fetch_channel(client, ch_id, oldest, latest, users, ch_name: str = "") -> tuple[list[dict], str | None]:
    """
    반환: (메시지 목록, 에러 메시지)
    에러 없으면 에러 메시지는 None
    """
    rows, cursor = [], None
    try:
        # public 채널만 자동 참여 시도 (channels:join 스코프 필요)
        # private 채널은 join API 미지원 → 수동 초대 후 바로 history 조회
        try:
            client.conversations_join(channel=ch_id)
        except SlackApiError as join_err:
            err_code = join_err.response.get("error", "")
            # 아래 코드는 정상 진행 — history 조회로 넘어감
            _SKIP_JOIN_ERRORS = (
                "already_in_channel",           # 이미 참여 중
                "method_not_supported_for_channel_type",  # private 채널
                "method_not_supported",
                "is_archived",                  # 아카이브된 채널
            )
            if err_code not in _SKIP_JOIN_ERRORS:
                return [], f"{ch_id}: join 실패 ({err_code})"

        while True:
            resp = client.conversations_history(
                channel=ch_id, oldest=oldest, latest=latest,
                cursor=cursor, limit=200,
            )
            for msg in resp.get("messages", []):
                if msg.get("type") != "message" or msg.get("subtype"):
                    continue
                rows.append({
                    "message_id": f"{ch_id}-{msg['ts']}",
                    "channel_id": ch_id,
                    "channel_name": ch_name,
                    "user_id": msg.get("user", ""),
                    "user_name": users.get(msg.get("user", ""), "unknown"),
                    "text": msg.get("text", ""),
                    "ts": float(msg["ts"]),
                    "thread_ts": msg.get("thread_ts"),
                    "reply_count": msg.get("reply_count", 0),
                    "reactions": msg.get("reactions", []),
                })
            cursor = resp.get("response_metadata", {}).get("next_cursor")
            if not cursor:
                break
            time.sleep(1.2)

    except SlackApiError as e:
        return [], f"{ch_id}: {e.response.get('error', str(e))}"

    return rows, None


def _to_ts(d: date) -> str:
    return str(datetime(d.year, d.month, d.day).timestamp())
