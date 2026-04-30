from __future__ import annotations

import networkx as nx


def write(graph: nx.Graph, stats: dict, clusters: dict) -> list[str]:
    insights = []
    insights.extend(summarize_top_channels(stats))
    insights.extend(summarize_top_collaborators(graph))
    insights.extend(summarize_clusters(clusters, graph))
    return insights


def _node_name(graph: nx.Graph, node: str) -> str:
    name = graph.nodes[node].get("name", node) if node in graph.nodes else node
    return name[:3]


def summarize_top_channels(stats: dict, top_n: int = 3) -> list[str]:
    if not stats:
        return ["분석할 채널 데이터가 없습니다."]

    sorted_channels = sorted(stats.items(), key=lambda x: x[1]["message_count"], reverse=True)
    lines = []
    for ch_id, data in sorted_channels[:top_n]:
        ch_label = data.get("channel_name") or ch_id
        lines.append(
            f"채널 {ch_label}에서 {data['message_count']:,}건의 메시지가 발생했습니다. "
            f"(활성 사용자 {data['active_users']}명, 피크 {data['peak_hour']}시)"
        )
    return lines


def summarize_top_collaborators(graph: nx.Graph, top_n: int = 5) -> list[str]:
    if graph.number_of_edges() == 0:
        return []

    edges = sorted(graph.edges(data=True), key=lambda e: e[2].get("weight", 1), reverse=True)
    lines = []
    for u, v, data in edges[:top_n]:
        u_name = _node_name(graph, u)
        v_name = _node_name(graph, v)
        lines.append(f"{u_name} ↔ {v_name} 간 협업 강도: {data.get('weight', 1)}점")
    return lines


def summarize_clusters(clusters: dict, graph: nx.Graph) -> list[str]:
    if not clusters:
        return []

    n_clusters = len(clusters)
    isolated = [n for n in graph.nodes() if graph.degree(n) == 0]

    lines = [f"{n_clusters}개의 협업 클러스터가 감지되었습니다."]
    if isolated:
        names = [_node_name(graph, n) for n in isolated]
        lines.append(f"독립 활동 중인 구성원: {', '.join(names)}")
    return lines
