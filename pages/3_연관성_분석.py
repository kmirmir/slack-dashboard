import streamlit as st
import networkx as nx

st.header("🔗 업무 연관성 클러스터 분석")

if "analysis_result" not in st.session_state:
    st.warning("홈에서 분석을 먼저 실행하세요.")
    st.stop()

result   = st.session_state["analysis_result"]
clusters = result["clusters"]
graph    = result["graph"]
insights = result["insights"]

CLUSTER_COLORS = [
    "#36C5F0", "#2EB67D", "#ECB22E", "#E01E5A",
    "#9B59B6", "#1ABC9C", "#E67E22", "#3498DB",
]

def node_name(node: str) -> str:
    name = graph.nodes[node].get("name", node) if node in graph.nodes else node
    return name[:3]

# 상단 메트릭
isolated = [n for n in graph.nodes() if graph.degree(n) == 0]
c1, c2, c3 = st.columns(3)
c1.metric("총 클러스터",         f"{len(clusters)}개")
c2.metric("총 구성원",            f"{graph.number_of_nodes()}명")
c3.metric("독립 활동 구성원",  f"{len(isolated)}명")

st.divider()

# 인사이트
st.subheader("💡 인사이트")
if insights:
    for insight in insights:
        st.info(insight)

st.divider()

# 클러스터 카드
st.subheader("👥 클러스터 구성")
if not clusters:
    st.info("클러스터 데이터가 없습니다.")
else:
    cols = st.columns(2)
    for i, (cluster_id, members) in enumerate(
        sorted(clusters.items(), key=lambda x: len(x[1]), reverse=True)
    ):
        color        = CLUSTER_COLORS[cluster_id % len(CLUSTER_COLORS)]
        member_names = [node_name(m) for m in members]
        intra_edges  = sum(1 for u, v in graph.edges() if u in members and v in members)
        inter_edges  = sum(1 for u, v in graph.edges() if (u in members) != (v in members))

        with cols[i % 2]:
            st.markdown(
                f"""<div style="
                    border: 1px solid {color};
                    border-left: 4px solid {color};
                    border-radius: 8px;
                    padding: 14px 16px;
                    margin-bottom: 12px;
                    background: rgba(13,17,23,0.6);
                ">
                <b style="color:{color}; font-size:15px">클러스터 {cluster_id + 1}</b>
                <span style="color:#8b949e; font-size:13px; margin-left:8px">{len(members)}명</span>
                <div style="margin-top:8px; font-size:13px; color:#e6edf3; line-height:1.8">
                    {'  ·  '.join(member_names)}
                </div>
                <div style="margin-top:10px; font-size:12px; color:#8b949e">
                    내부 연결 {intra_edges}개 · 외부 연결 {inter_edges}개
                </div>
                </div>""",
                unsafe_allow_html=True,
            )

st.divider()

# 독립 활동 구성원
if isolated:
    st.subheader("🚶 독립 활동 구성원")
    st.caption("다른 구성원과 협업 기록이 없는 구성원입니다.")
    iso_names  = [node_name(n) for n in isolated]
    cols_iso   = st.columns(min(4, len(iso_names)))
    for i, name in enumerate(iso_names):
        cols_iso[i % 4].markdown(
            f"<div style='background:#21262d;border-radius:6px;padding:8px 12px;"
            f"text-align:center;font-size:13px;margin-bottom:6px'>{name}</div>",
            unsafe_allow_html=True,
        )
