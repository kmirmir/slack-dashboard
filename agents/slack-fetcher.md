# slack-fetcher.md

## 역할

Slack API를 호출해 원시 메시지 데이터를 수집하고, 정규화된 DataFrame으로 반환한다.
**모든 Slack API 호출은 이 모듈에서만 수행한다.**

## 핵심 함수

```python
def fetch(params: dict) -> pd.DataFrame:
    """
    params:
        workspace_id  : str
        channel_ids   : list[str]   # 빈 리스트면 접근 가능한 전체 채널
        date_from     : date
        date_to       : date

    returns: DataFrame with columns —
        message_id   : str
        channel_id   : str
        channel_name : str
        user_id      : str
        user_name    : str
        text         : str
        ts           : datetime
        thread_ts    : str | None   # None이면 일반 메시지
        reply_count  : int
        reactions    : list[dict]
    """

def get_channels(workspace_id: str) -> list[dict]:
    """접근 가능한 채널 목록 반환 (id, name, member_count)"""

def get_users(workspace_id: str) -> dict[str, str]:
    """user_id → user_name 매핑 반환"""
```

## Slack API 사용 범위

| API 메서드 | 용도 |
|-----------|------|
| `conversations.list` | 채널 목록 |
| `conversations.history` | 채널 메시지 |
| `conversations.replies` | 스레드 답글 |
| `users.list` | 사용자 정보 |

## 페이지네이션 · 레이트 리밋

- `conversations.history` / `conversations.replies` 는 커서 기반 페이지네이션 처리
- Slack Tier 3 (50 req/min) 기준으로 `time.sleep(1.2)` 적용
- 429 응답 시 `retry_after` 헤더 값만큼 대기 후 1회 재시도

## 환경변수

```
SLACK_BOT_TOKEN   — xoxb-... (Bot User OAuth Token)
SLACK_WORKSPACE_ID — T...
```

## 필요 Bot Token Scopes

`channels:history`, `channels:read`, `users:read`, `groups:history`, `groups:read`
