# Architecture

## 전체 구조

```
Slack API
  └→ agents/slack_fetcher.py    Slack API 전담 모듈
       └→ agents/orchestrator.py  실행 흐름 조율
            ├→ agents/graph_analyzer.py  NetworkX 그래프 분석
            └→ agents/insight_writer.py  자연어 인사이트 생성
                     ↓
            app.py + pages/             Streamlit UI 렌더링
            components/sidebar.py       공용 사이드바 파라미터 입력
```

## 상태 관리

`st.session_state` 에 분석 결과를 캐싱. orchestrator가 파라미터 해시 기반으로 캐시 유효성을 판단한다.

| 키 | 설명 |
|----|------|
| `analysis_result` | 최신 분석 결과 전체 dict |
| `analysis_params` | 결과를 생성한 파라미터 (캐시 무효화 판단) |
| `is_loading` | 로딩 스피너 표시 여부 |

## 배포 단계

1. **Streamlit Community Cloud** — 개발/데모용, secrets.toml로 환경변수 관리
2. **Docker + GCP Cloud Run** — 상용 배포, PostgreSQL 스냅샷 + Redis 캐시 활용
