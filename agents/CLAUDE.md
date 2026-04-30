# agents/CLAUDE.md

이 디렉토리의 각 에이전트 모듈에 대한 개요. 상세 스펙은 각 md 파일 참고.

## 에이전트 목록

| 파일 | 역할 | 입력 | 출력 |
|------|------|------|------|
| `orchestrator.py` | 실행 흐름 조율, 상태 관리 | 사용자 파라미터 | 완성된 분석 결과 dict |
| `slack_fetcher.py` | Slack API 호출, 원시 데이터 수집 | workspace_id, 기간, 채널 목록 | 정규화된 메시지 DataFrame |
| `graph_analyzer.py` | 네트워크 그래프 생성, 클러스터 분석 | 메시지 DataFrame | NetworkX Graph, 클러스터 dict |
| `insight_writer.py` | 분석 결과 → 자연어 인사이트 | Graph + 통계 데이터 | 인사이트 문자열 리스트 |

## 호출 규칙

```
app.py / pages/
    └→ orchestrator.run(params)
            ├→ slack_fetcher.fetch(...)
            ├→ graph_analyzer.analyze(...)
            └→ insight_writer.write(...)
```

- **에이전트끼리 직접 import/호출 금지** — orchestrator만 각 에이전트를 호출한다
- 모든 중간 결과는 orchestrator가 수집해 `st.session_state`에 저장
- 각 에이전트 함수는 순수 함수(pure function)에 가깝게 설계 — 사이드이펙트 최소화

## 상세 스펙

- [orchestrator.md](orchestrator.md)
- [slack-fetcher.md](slack-fetcher.md)
- [graph-analyzer.md](graph-analyzer.md)
- [insight-writer.md](insight-writer.md)
