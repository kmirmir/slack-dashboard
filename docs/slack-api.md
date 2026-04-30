# Slack API

## 사용 API 목록

| 메서드 | 용도 | Tier |
|--------|------|------|
| `conversations.list` | 채널 목록 조회 | Tier 2 (20 req/min) |
| `conversations.history` | 채널 메시지 수집 | Tier 3 (50 req/min) |
| `conversations.replies` | 스레드 답글 수집 | Tier 3 |
| `users.list` | 사용자 정보 조회 | Tier 2 |

## Bot Token Scopes

```
channels:history
channels:read
groups:history
groups:read
users:read
```

## 레이트 리밋 처리

- Tier 3 기준 요청 사이 `time.sleep(1.2)` 적용
- 429 응답 시 `retry_after` 헤더 값만큼 대기 후 1회 재시도
- 모든 호출은 `agents/slack_fetcher.py`에서만 수행

## 페이지네이션

`conversations.history`, `conversations.replies`는 커서 기반 페이지네이션.
`response_metadata.next_cursor`가 빈 문자열이면 마지막 페이지.
