import pandas as pd
import networkx as nx
import pytest
from agents.graph_analyzer import build_network_graph, compute_channel_stats, detect_clusters


@pytest.fixture
def sample_df():
    return pd.DataFrame([
        {
            "message_id": "C01-1",
            "channel_id": "C01",
            "channel_name": "general",
            "user_id": "U01",
            "user_name": "alice",
            "text": "안녕하세요 <@U02>",
            "ts": pd.Timestamp("2024-01-15 09:00:00"),
            "thread_ts": None,
            "reply_count": 0,
            "reactions": [],
        },
        {
            "message_id": "C01-2",
            "channel_id": "C01",
            "channel_name": "general",
            "user_id": "U02",
            "user_name": "bob",
            "text": "반갑습니다",
            "ts": pd.Timestamp("2024-01-15 09:05:00"),
            "thread_ts": "1705312800.0",
            "reply_count": 1,
            "reactions": [],
        },
    ])


def test_build_network_graph_creates_edge_on_mention(sample_df):
    G = build_network_graph(sample_df)
    assert G.has_edge("U01", "U02")
    assert G["U01"]["U02"]["weight"] == 3


def test_compute_channel_stats_counts_messages(sample_df):
    stats = compute_channel_stats(sample_df)
    assert "C01" in stats
    assert stats["C01"]["message_count"] == 2
    assert stats["C01"]["active_users"] == 2


def test_detect_clusters_returns_dict():
    G = nx.Graph()
    G.add_edge("U01", "U02", weight=3)
    clusters = detect_clusters(G)
    assert isinstance(clusters, dict)
    assert len(clusters) >= 1
