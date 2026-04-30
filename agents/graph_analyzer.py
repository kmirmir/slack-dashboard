from __future__ import annotations

import re

import networkx as nx
import pandas as pd
import plotly.graph_objects as go

try:
    import community as community_louvain
    _LOUVAIN_AVAILABLE = True
except ImportError:
    _LOUVAIN_AVAILABLE = False

try:
    from pyvis.network import Network
    _PYVIS_AVAILABLE = True
except ImportError:
    _PYVIS_AVAILABLE = False


def analyze(messages_df: pd.DataFrame) -> dict:
    graph = build_network_graph(messages_df)
    clusters = detect_clusters(graph)
    stats = compute_channel_stats(messages_df)
    return {"graph": graph, "clusters": clusters, "stats": stats}


def build_network_graph(messages_df: pd.DataFrame) -> nx.Graph:
    G = nx.Graph()
    if messages_df.empty:
        return G

    # user_id → user_name 매핑 (노드 표시명으로 사용)
    id_to_name = dict(zip(messages_df["user_id"], messages_df["user_name"]))

    def _ensure_node(uid: str):
        if uid and uid not in G:
            G.add_node(uid, name=id_to_name.get(uid, uid)[:3])

    # 멘션 기반 엣지 (가중치 3)
    mention_re = re.compile(r"<@([A-Z0-9]+)>")
    for _, row in messages_df.iterrows():
        src = row["user_id"]
        for tgt in mention_re.findall(row.get("text", "")):
            if src and tgt and src != tgt:
                _ensure_node(src)
                _ensure_node(tgt)
                if G.has_edge(src, tgt):
                    G[src][tgt]["weight"] += 3
                else:
                    G.add_edge(src, tgt, weight=3)

    # 스레드 답글 기반 엣지 (가중치 2)
    thread_msgs = messages_df[messages_df["thread_ts"].notna()]
    for thread_ts, group in thread_msgs.groupby("thread_ts"):
        users = group["user_id"].unique().tolist()
        for uid in users:
            _ensure_node(uid)
        for i, u1 in enumerate(users):
            for u2 in users[i + 1:]:
                if u1 and u2:
                    if G.has_edge(u1, u2):
                        G[u1][u2]["weight"] += 2
                    else:
                        G.add_edge(u1, u2, weight=2)

    return G


def detect_clusters(graph: nx.Graph) -> dict:
    if graph.number_of_nodes() == 0:
        return {}
    if _LOUVAIN_AVAILABLE:
        partition = community_louvain.best_partition(graph)
    else:
        partition = {node: i for i, node in enumerate(graph.nodes())}

    clusters: dict[int, list] = {}
    for node, cluster_id in partition.items():
        clusters.setdefault(cluster_id, []).append(node)
    return clusters


def compute_channel_stats(messages_df: pd.DataFrame) -> dict:
    if messages_df.empty:
        return {}
    stats = {}
    for ch_id, group in messages_df.groupby("channel_id"):
        daily = group.groupby(group["ts"].dt.date).size()
        ch_name = group["channel_name"].iloc[0] if group["channel_name"].iloc[0] else ch_id
        stats[ch_id] = {
            "channel_name": ch_name,
            "message_count": len(group),
            "active_users": group["user_id"].nunique(),
            "peak_hour": int(group["ts"].dt.hour.mode()[0]) if not group.empty else 0,
            "daily_counts": daily,
        }
    return stats


def to_plotly_bar(stats: dict) -> go.Figure:
    sorted_stats = sorted(stats.items(), key=lambda x: x[1]["message_count"], reverse=True)
    names  = [v.get("channel_name") or k for k, v in sorted_stats]
    counts = [v["message_count"] for _, v in sorted_stats]

    fig = go.Figure(go.Bar(
        x=counts, y=names, orientation="h",
        marker_color="#36C5F0",
        text=counts, textposition="outside",
    ))
    fig.update_layout(
        title="채널별 메시지 수",
        xaxis_title="메시지 수",
        yaxis=dict(autorange="reversed"),
        margin=dict(l=10, r=40, t=40, b=10),
        height=max(300, len(names) * 36),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#fafafa",
    )
    return fig


def to_d3_json(graph: nx.Graph, clusters: dict) -> dict:
    """NetworkX 그래프 → D3.js force graph용 JSON"""
    node_to_cluster = {n: cid for cid, members in clusters.items() for n in members}
    nodes = [
        {
            "id": node,
            "name": graph.nodes[node].get("name", node)[:3],
            "cluster": node_to_cluster.get(node, 0),
            "degree": graph.degree(node),
        }
        for node in graph.nodes()
    ]
    links = [
        {"source": u, "target": v, "weight": data.get("weight", 1)}
        for u, v, data in graph.edges(data=True)
    ]
    return {"nodes": nodes, "links": links}


def to_heatmap_fig(messages_df: pd.DataFrame, channel_id: str | None = None) -> go.Figure:
    """요일×시간 활동 히트맵. channel_id=None이면 전체 채널 합산."""
    df = messages_df if channel_id is None else messages_df[messages_df["channel_id"] == channel_id]
    if df.empty:
        return go.Figure()

    DAY_LABELS = ["월", "화", "수", "목", "금", "토", "일"]
    pivot = (
        df.assign(dow=df["ts"].dt.dayofweek, hour=df["ts"].dt.hour)
        .groupby(["dow", "hour"])
        .size()
        .unstack(fill_value=0)
        .reindex(index=range(7), columns=range(24), fill_value=0)
    )

    fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[f"{h}시" for h in range(24)],
        y=DAY_LABELS,
        colorscale="Blues",
        hoverongaps=False,
        hovertemplate="%{y} %{x} — %{z}건<extra></extra>",
    ))
    fig.update_layout(
        height=280,
        margin=dict(l=0, r=0, t=10, b=0),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#fafafa",
        xaxis=dict(side="top"),
    )
    return fig


def to_pyvis_network(graph: nx.Graph, clusters: dict) -> "Network | None":
    if not _PYVIS_AVAILABLE or graph.number_of_nodes() == 0:
        return None

    node_to_cluster = {n: cid for cid, nodes in clusters.items() for n in nodes}
    colors = ["#e74c3c", "#3498db", "#2ecc71", "#f39c12", "#9b59b6",
              "#1abc9c", "#e67e22", "#34495e"]

    net = Network(height="600px", width="100%", bgcolor="#ffffff", font_color="black")
    for node in graph.nodes():
        cid = node_to_cluster.get(node, 0)
        net.add_node(node, label=node, color=colors[cid % len(colors)])
    for u, v, data in graph.edges(data=True):
        net.add_edge(u, v, value=data.get("weight", 1))
    return net
