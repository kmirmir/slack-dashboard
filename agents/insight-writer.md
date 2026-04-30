# insight-writer.md

## 역할

그래프 분석 결과와 통계 데이터를 받아 사람이 읽을 수 있는 자연어 인사이트 문장을 생성한다.
현재는 규칙 기반(rule-based) 템플릿으로 구현하며, 이후 LLM 연동으로 확장 가능하다.

## 핵심 함수

```python
def write(graph: nx.Graph, stats: dict, clusters: dict) -> list[str]:
    """
    returns: 인사이트 문장 리스트 (UI에서 순서대로 표시)

    예시 출력:
        [
          "지난 30일간 가장 활발한 채널은 #general (1,240건)입니다.",
          "김철수 ↔ 이영희 간 협업 강도가 팀 내 최상위 5%입니다.",
          "개발팀과 마케팅팀 간 채널 간 교류가 전월 대비 23% 감소했습니다.",
          "3개의 독립적인 협업 클러스터가 감지되었습니다.",
        ]
    """

def summarize_top_channels(stats: dict, top_n: int = 3) -> list[str]:
    """활동량 상위 N개 채널 인사이트"""

def summarize_top_collaborators(graph: nx.Graph, top_n: int = 5) -> list[str]:
    """엣지 가중치 상위 N쌍 협업자 인사이트"""

def summarize_clusters(clusters: dict, graph: nx.Graph) -> list[str]:
    """클러스터 개수 및 고립 노드 현황 인사이트"""

def summarize_trend(stats: dict) -> list[str]:
    """전주/전월 대비 활동량 변화 인사이트 (데이터 충분 시)"""
```

## 인사이트 우선순위

1. 채널 활동량 요약 (항상 생성)
2. 협업 강도 상위 쌍 (그래프 엣지 ≥ 1개일 때)
3. 클러스터 요약 (클러스터 ≥ 2개일 때)
4. 트렌드 변화 (비교 기간 데이터 존재 시)

## 확장 포인트

LLM 연동 시 이 모듈만 교체하면 된다:

```python
# 현재: 규칙 기반
def write(...) -> list[str]:
    return _rule_based_write(graph, stats, clusters)

# 확장: LLM 기반 (Claude API 등)
def write(...) -> list[str]:
    return _llm_write(graph, stats, clusters)
```
