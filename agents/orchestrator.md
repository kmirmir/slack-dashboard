# orchestrator.md

## 역할

에이전트 실행 순서를 조율하고, 중간 결과를 수집해 `st.session_state`에 저장한다.
`app.py`와 `pages/`의 유일한 에이전트 호출 창구.

## 핵심 함수

```python
def run(params: dict) -> dict:
    """
    params:
        workspace_id  : str   — Slack 워크스페이스 ID
        channel_ids   : list  — 분석할 채널 ID 목록 (빈 리스트면 전체)
        date_from     : date  — 분석 시작일
        date_to       : date  — 분석 종료일
        refresh_cache : bool  — True면 캐시 무시하고 재수집

    returns:
        {
          "messages_df"  : pd.DataFrame,   # 수집된 메시지
          "graph"        : nx.Graph,        # 협업 네트워크
          "clusters"     : dict,            # 연관성 클러스터
          "insights"     : list[str],       # 자연어 인사이트
          "stats"        : dict,            # 채널별 집계 통계
        }
    """
```

## 실행 흐름

```
1. params 유효성 검사
2. st.session_state 캐시 확인 → 유효하면 즉시 반환
3. slack_fetcher.fetch(params)        → messages_df
4. graph_analyzer.analyze(messages_df) → graph, clusters, stats
5. insight_writer.write(graph, stats)  → insights
6. 결과 dict 조립 → st.session_state["analysis_result"] 저장
7. 반환
```

## 상태 관리

`st.session_state` 키:

| 키 | 타입 | 설명 |
|----|------|------|
| `analysis_result` | dict | 최신 분석 결과 전체 |
| `analysis_params` | dict | 결과를 생성한 파라미터 (캐시 무효화 판단용) |
| `is_loading` | bool | 로딩 스피너 표시 여부 |

## 에러 처리

- `SlackFetchError` — 수집 실패 시 `st.error()` 표시 후 중단
- `GraphAnalysisError` — 분석 실패 시 부분 결과라도 반환
- 네트워크 타임아웃은 `slack_fetcher`에서 재시도 후 최종 실패 시 예외 전파
