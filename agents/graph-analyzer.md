# graph-analyzer.md

## 역할

정규화된 메시지 DataFrame을 받아 협업 네트워크 그래프와 클러스터를 생성한다.
NetworkX로 그래프를 구성하고, Plotly / Pyvis용 시각화 데이터를 반환한다.

## 핵심 함수

```python
def analyze(messages_df: pd.DataFrame) -> dict:
    """
    returns:
        {
          "graph"    : nx.Graph,       # 협업 네트워크 (노드=사용자, 엣지=상호작용)
          "clusters" : dict,           # {cluster_id: [user_id, ...]}
          "stats"    : dict,           # 채널별·사용자별 집계 통계
        }
    """

def build_network_graph(messages_df: pd.DataFrame) -> nx.Graph:
    """
    엣지 가중치 = 두 사용자 간 상호작용 횟수
    (멘션, 스레드 답글, 같은 채널 동시 활동 포함)
    """

def detect_clusters(graph: nx.Graph) -> dict:
    """Louvain 커뮤니티 감지 알고리즘 사용 (python-louvain)"""

def compute_channel_stats(messages_df: pd.DataFrame) -> dict:
    """
    returns:
        {
          channel_id: {
            "message_count": int,
            "active_users" : int,
            "peak_hour"    : int,        # 0-23
            "daily_counts" : pd.Series,  # date → count
          }
        }
    """

def to_plotly_bar(stats: dict) -> go.Figure:
    """채널별 활동량 막대 그래프 반환"""

def to_pyvis_network(graph: nx.Graph, clusters: dict) -> Network:
    """Pyvis Network 객체 반환 — 클러스터별 색상 적용"""
```

## 그래프 엣지 가중치 정의

| 상호작용 유형 | 가중치 |
|-------------|-------|
| 직접 멘션 (`@user`) | 3 |
| 스레드 답글 | 2 |
| 같은 채널 같은 시간대 활동 (1시간 이내) | 1 |

## 의존성

```
networkx
python-louvain   # community 패키지
plotly
pyvis
pandas
```
