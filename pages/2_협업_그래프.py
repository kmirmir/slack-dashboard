import json
import streamlit as st
import streamlit.components.v1 as components

st.header("🕸️ 협업 네트워크 그래프")

if "analysis_result" not in st.session_state:
    st.warning("홈에서 분석을 먼저 실행하세요.")
    st.stop()

result   = st.session_state["analysis_result"]
graph    = result["graph"]
clusters = result["clusters"]

if graph.number_of_nodes() == 0:
    st.info("그래프를 구성할 데이터가 없습니다.")
    st.stop()

from agents.graph_analyzer import to_d3_json
d3_data = to_d3_json(graph, clusters)

# 상단 메트릭
c1, c2, c3 = st.columns(3)
c1.metric("구성원 (노드)", f"{graph.number_of_nodes()}명")
c2.metric("협업 연결 (엣지)", f"{graph.number_of_edges()}쌍")
c3.metric("클러스터", f"{len(clusters)}개")

st.divider()

# 컨트롤
col_ctrl1, col_ctrl2, col_ctrl3 = st.columns([2, 2, 3])
with col_ctrl1:
    charge = st.slider("노드 반발력", -500, -30, -120, step=10,
                       help="값이 클수록 노드가 넓게 퍼집니다")
with col_ctrl2:
    link_dist = st.slider("링크 거리", 30, 200, 80, step=10,
                          help="엣지 기본 길이")
with col_ctrl3:
    min_weight = st.slider("최소 협업 강도 필터", 1, 20, 1, step=1,
                           help="이 값 미만의 엣지는 숨깁니다")

# 필터 적용
filtered_links = [l for l in d3_data["links"] if l["weight"] >= min_weight]
active_ids     = {l["source"] for l in filtered_links} | {l["target"] for l in filtered_links}
filtered_nodes = [n for n in d3_data["nodes"] if n["id"] in active_ids] or d3_data["nodes"]
graph_json     = json.dumps({"nodes": filtered_nodes, "links": filtered_links})

# 클러스터 색상 팔레트
CLUSTER_COLORS = [
    "#36C5F0", "#2EB67D", "#ECB22E", "#E01E5A",
    "#9B59B6", "#1ABC9C", "#E67E22", "#3498DB",
]

d3_html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: #0d1117; font-family: 'Segoe UI', sans-serif; overflow: hidden; }}
  #graph-container {{ width: 100%; height: 620px; position: relative; }}
  svg {{ width: 100%; height: 100%; }}
  .link {{ stroke-opacity: 0.5; }}
  .node circle {{
    stroke-width: 2;
    cursor: grab;
    transition: r 0.2s;
  }}
  .node circle:active {{ cursor: grabbing; }}
  .node text {{
    font-size: 11px;
    fill: #e6edf3;
    pointer-events: none;
    text-shadow: 0 1px 3px #0d1117;
  }}
  #tooltip {{
    position: absolute;
    background: rgba(13,17,23,0.92);
    border: 1px solid #30363d;
    border-radius: 8px;
    color: #e6edf3;
    font-size: 13px;
    padding: 10px 14px;
    pointer-events: none;
    display: none;
    line-height: 1.6;
    max-width: 220px;
    z-index: 10;
  }}
  #legend {{
    position: absolute;
    top: 12px;
    right: 12px;
    background: rgba(13,17,23,0.85);
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 10px 14px;
    color: #e6edf3;
    font-size: 12px;
    line-height: 1.8;
  }}
  #controls {{
    position: absolute;
    bottom: 14px;
    left: 14px;
    display: flex;
    gap: 6px;
  }}
  .ctrl-btn {{
    background: rgba(30,38,50,0.9);
    border: 1px solid #30363d;
    border-radius: 6px;
    color: #e6edf3;
    padding: 5px 12px;
    cursor: pointer;
    font-size: 13px;
  }}
  .ctrl-btn:hover {{ background: #21262d; }}
</style>
</head>
<body>
<div id="graph-container">
  <svg id="svg"></svg>
  <div id="tooltip"></div>
  <div id="legend"></div>
  <div id="controls">
    <button class="ctrl-btn" onclick="zoomIn()">＋</button>
    <button class="ctrl-btn" onclick="zoomOut()">－</button>
    <button class="ctrl-btn" onclick="resetZoom()">↺ 초기화</button>
  </div>
</div>

<script src="https://d3js.org/d3.v7.min.js"></script>
<script>
const rawData  = {graph_json};
const COLORS   = {json.dumps(CLUSTER_COLORS)};
const CHARGE   = {charge};
const LINK_DIST = {link_dist};

const container = document.getElementById("graph-container");
const W = container.clientWidth;
const H = container.clientHeight;

const svg = d3.select("#svg");
const g   = svg.append("g");

// 줌
const zoom = d3.zoom()
  .scaleExtent([0.1, 6])
  .on("zoom", e => g.attr("transform", e.transform));
svg.call(zoom);

// 클러스터별 색상
const clusterIds = [...new Set(rawData.nodes.map(n => n.cluster))].sort();
const colorMap   = {{}};
clusterIds.forEach((cid, i) => colorMap[cid] = COLORS[i % COLORS.length]);

// 범례
const legend = document.getElementById("legend");
legend.innerHTML = "<b style='font-size:13px'>클러스터</b><br>" +
  clusterIds.map(cid =>
    `<span style="display:inline-block;width:10px;height:10px;border-radius:50%;
     background:${{colorMap[cid]}};margin-right:6px;vertical-align:middle"></span>클러스터 ${{cid + 1}}`
  ).join("<br>");

// 엣지 두께 스케일
const weightMax   = d3.max(rawData.links, d => d.weight) || 1;
const strokeScale = d3.scaleLinear().domain([1, weightMax]).range([1, 6]);

// 노드 반지름 스케일
const degreeMax = d3.max(rawData.nodes, d => d.degree) || 1;
const rScale    = d3.scaleLinear().domain([0, degreeMax]).range([6, 22]);

// 시뮬레이션
const simulation = d3.forceSimulation(rawData.nodes)
  .force("link",   d3.forceLink(rawData.links).id(d => d.id).distance(LINK_DIST))
  .force("charge", d3.forceManyBody().strength(CHARGE))
  .force("center", d3.forceCenter(W / 2, H / 2))
  .force("collision", d3.forceCollide().radius(d => rScale(d.degree) + 4));

// 엣지
const link = g.append("g")
  .selectAll("line")
  .data(rawData.links)
  .join("line")
  .attr("class", "link")
  .attr("stroke", d => colorMap[rawData.nodes.find(n => n.id === (d.source.id || d.source))?.cluster] || "#555")
  .attr("stroke-width", d => strokeScale(d.weight));

// 노드 그룹
const node = g.append("g")
  .selectAll("g")
  .data(rawData.nodes)
  .join("g")
  .attr("class", "node")
  .call(d3.drag()
    .on("start", dragStart)
    .on("drag",  dragged)
    .on("end",   dragEnd)
  );

// 글로우 필터
const defs = svg.append("defs");
clusterIds.forEach(cid => {{
  const f = defs.append("filter").attr("id", `glow-${{cid}}`);
  f.append("feGaussianBlur").attr("stdDeviation", "3").attr("result", "blur");
  const merge = f.append("feMerge");
  merge.append("feMergeNode").attr("in", "blur");
  merge.append("feMergeNode").attr("in", "SourceGraphic");
}});

// 원
node.append("circle")
  .attr("r",    d => rScale(d.degree))
  .attr("fill", d => colorMap[d.cluster] + "33")
  .attr("stroke", d => colorMap[d.cluster])
  .attr("filter", d => `url(#glow-${{d.cluster}})`);

// 이름 레이블 (degree 높을 때만)
node.filter(d => d.degree >= 2)
  .append("text")
  .attr("dy", d => rScale(d.degree) + 13)
  .attr("text-anchor", "middle")
  .text(d => d.name);

// 툴팁
const tooltip = document.getElementById("tooltip");
node
  .on("mouseover", (event, d) => {{
    tooltip.style.display = "block";
    tooltip.innerHTML =
      `<b>${{d.name}}</b><br>` +
      `클러스터: ${{d.cluster + 1}}<br>` +
      `연결 수: ${{d.degree}}개`;
    d3.select(event.currentTarget).select("circle")
      .attr("r", rScale(d.degree) * 1.3)
      .attr("fill", colorMap[d.cluster] + "66");
  }})
  .on("mousemove", event => {{
    tooltip.style.left = (event.offsetX + 16) + "px";
    tooltip.style.top  = (event.offsetY - 10) + "px";
  }})
  .on("mouseout", (event, d) => {{
    tooltip.style.display = "none";
    d3.select(event.currentTarget).select("circle")
      .attr("r", rScale(d.degree))
      .attr("fill", colorMap[d.cluster] + "33");
  }});

// 클릭: 연결된 노드 하이라이트
node.on("click", (event, d) => {{
  const connected = new Set(
    rawData.links
      .filter(l => (l.source.id || l.source) === d.id || (l.target.id || l.target) === d.id)
      .flatMap(l => [(l.source.id || l.source), (l.target.id || l.target)])
  );
  node.select("circle")
    .attr("opacity", n => connected.has(n.id) ? 1 : 0.2);
  link.attr("opacity", l =>
    (l.source.id || l.source) === d.id || (l.target.id || l.target) === d.id ? 1 : 0.05
  );
}});
svg.on("click", e => {{
  if (e.target === svg.node()) {{
    node.select("circle").attr("opacity", 1);
    link.attr("opacity", 0.5);
  }}
}});

// 시뮬레이션 tick
simulation.on("tick", () => {{
  link
    .attr("x1", d => d.source.x).attr("y1", d => d.source.y)
    .attr("x2", d => d.target.x).attr("y2", d => d.target.y);
  node.attr("transform", d => `translate(${{d.x}},${{d.y}})`);
}});

// 드래그
function dragStart(event, d) {{
  if (!event.active) simulation.alphaTarget(0.3).restart();
  d.fx = d.x; d.fy = d.y;
}}
function dragged(event, d) {{
  d.fx = event.x; d.fy = event.y;
}}
function dragEnd(event, d) {{
  if (!event.active) simulation.alphaTarget(0);
  d.fx = null; d.fy = null;
}}

// 줌 버튼
function zoomIn()    {{ svg.transition().call(zoom.scaleBy, 1.4); }}
function zoomOut()   {{ svg.transition().call(zoom.scaleBy, 0.7); }}
function resetZoom() {{ svg.transition().call(zoom.transform, d3.zoomIdentity.translate(W/2, H/2).scale(0.9).translate(-W/2, -H/2)); }}
</script>
</body>
</html>"""

components.html(d3_html, height=640, scrolling=False)

st.divider()

# 협업 강도 상위 쌍 테이블
st.subheader("🤝 협업 강도 상위 10쌍")
import pandas as pd
edges_data = sorted(graph.edges(data=True), key=lambda e: e[2].get("weight", 1), reverse=True)
if edges_data:
    rows = []
    for u, v, data in edges_data[:10]:
        u_name = (graph.nodes[u].get("name", u) if u in graph.nodes else u)[:3]
        v_name = (graph.nodes[v].get("name", v) if v in graph.nodes else v)[:3]
        rows.append({"구성원 A": u_name, "구성원 B": v_name, "협업 강도": data.get("weight", 1)})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
