# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Slack 워크스페이스의 커뮤니케이션 데이터를 분석해 팀 협업 패턴을 시각화하는 내부 분석 도구.
채널별 활동량, 협업자 간 네트워크 그래프, 업무 연관성 클러스터를 제공한다.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Web App | Streamlit (Python 3.11+) |
| Graph (기본) | Plotly |
| Graph (네트워크) | Pyvis |
| 데이터 분석 | Pandas, NetworkX |
| Slack 연동 | slack-sdk (Python) |
| DB | PostgreSQL (데이터 스냅샷), Redis (캐시) |
| Deployment | Streamlit Community Cloud → Docker + GCP Cloud Run |

## Commands

```bash
# 의존성 설치
pip install -r requirements.txt

# 앱 실행 (로컬)
streamlit run app.py

# 테스트 실행
pytest

# 단일 테스트 파일 실행
pytest tests/test_graph_analyzer.py -v

# 린트 / 포맷
ruff check .
ruff format .
```

## Project Structure

```
slack-dashboard/
├── app.py                     # Streamlit 진입점
├── agents/                    # 멀티 에이전트 모듈
│   ├── CLAUDE.md
│   ├── orchestrator.py        # 에이전트 실행 순서 조율, 상태 관리
│   ├── slack_fetcher.py       # Slack API 호출, 원시 데이터 수집
│   ├── graph_analyzer.py      # 네트워크 그래프 생성, 클러스터 분석
│   └── insight_writer.py      # 분석 결과 → 자연어 인사이트 변환
├── pages/                     # Streamlit 멀티페이지
│   ├── 1_채널_활동량.py
│   ├── 2_협업_그래프.py
│   └── 3_연관성_분석.py
├── components/                # 재사용 UI 컴포넌트
├── data/                      # 로컬 캐시 / 샘플 데이터
├── docs/                      # 상세 설계 문서
│   ├── architecture.md
│   ├── slack-api.md
│   └── deployment.md
├── tests/
├── .env.example
└── requirements.txt
```

## Architecture

### 데이터 흐름

```
Slack API
  └→ slack_fetcher.py   # API 호출 전담
       └→ orchestrator.py  # 실행 순서 조율
            ├→ graph_analyzer.py   # NetworkX 그래프 계산
            └→ insight_writer.py   # 인사이트 텍스트 생성
                    ↓
             app.py / pages/       # st.session_state로 결과 캐싱 후 렌더링
```

### 에이전트 간 호출 규칙

- 에이전트끼리 직접 호출 금지 — **반드시 orchestrator 경유**
- orchestrator가 중간 상태를 `st.session_state`에 보관
- 모든 Slack API 호출은 `slack_fetcher.py`를 통해서만 수행
- 그래프 계산 로직은 `graph_analyzer.py`에만 위치

## Rules

**DO**
- `app.py`와 `pages/`는 UI 렌더링과 에이전트 호출만 담당
- 환경변수는 `.env` + `python-dotenv`로 관리 (Streamlit Cloud는 `secrets.toml`)
- 함수명·변수명·파일명은 `snake_case`

**DO NOT**
- `app.py`에 비즈니스 로직 직접 작성 금지
- Slack 토큰 코드 하드코딩 금지
- `st.experimental_*` deprecated API 사용 금지

## Environment Variables

```
SLACK_BOT_TOKEN=xoxb-...
SLACK_WORKSPACE_ID=T...
POSTGRES_URL=postgresql://...
REDIS_URL=redis://...
```

`.env.example` 참고. Streamlit Cloud 배포 시 앱 설정의 Secrets 섹션에 등록.

## Reference Docs

- Slack API 스펙: [docs/slack-api.md](docs/slack-api.md)
- 전체 아키텍처: [docs/architecture.md](docs/architecture.md)
- 배포 절차: [docs/deployment.md](docs/deployment.md)
- 에이전트 상세: [agents/CLAUDE.md](agents/CLAUDE.md)
