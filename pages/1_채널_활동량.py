import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from agents.graph_analyzer import to_plotly_bar, to_heatmap_fig

st.header("📈 채널별 활동량")

if "analysis_result" not in st.session_state:
    st.warning("홈에서 분석을 먼저 실행하세요.")
    st.stop()

result      = st.session_state["analysis_result"]
stats       = result["stats"]
messages_df = result.get("messages_df", pd.DataFrame())

if not stats:
    st.info("표시할 데이터가 없습니다.")
    st.stop()

# 상단 요약 메트릭
total_msg   = sum(v["message_count"] for v in stats.values())
total_users = sum(v["active_users"]   for v in stats.values())
top_ch      = max(stats.items(), key=lambda x: x[1]["message_count"])
top_name    = top_ch[1].get("channel_name") or top_ch[0]

c1, c2, c3 = st.columns(3)
c1.metric("총 메시지",      f"{total_msg:,}건")
c2.metric("총 활성 사용자", f"{total_users:,}명")
c3.metric("최다 활동 채널", f"#{top_name}")

st.divider()

# 채널별 활동량 가로 막대 그래프
st.subheader("채널별 메시지 수")
st.plotly_chart(to_plotly_bar(stats), use_container_width=True)

st.divider()

# 전체 요일×시간 히트맵
st.subheader("🗓️ 요일 · 시간대별 활동 히트맵 (전체)")
if not messages_df.empty:
    st.plotly_chart(to_heatmap_fig(messages_df), use_container_width=True)
else:
    st.caption("메시지 데이터가 없습니다.")

st.divider()

# 채널 상세
st.subheader("채널 상세")
sorted_stats = sorted(stats.items(), key=lambda x: x[1]["message_count"], reverse=True)

for ch_id, data in sorted_stats:
    ch_name = data.get("channel_name") or ch_id
    with st.expander(f"#{ch_name}  —  {data['message_count']:,}건", expanded=False):

        m1, m2, m3 = st.columns(3)
        m1.metric("메시지 수",    f"{data['message_count']:,}건")
        m2.metric("활성 사용자", f"{data['active_users']}명")
        m3.metric("피크 시간대", f"{data['peak_hour']}시")

        tab_daily, tab_heatmap = st.tabs(["일별 추이", "요일×시간 히트맵"])

        with tab_daily:
            daily = data["daily_counts"]
            if not daily.empty:
                df_daily = daily.reset_index()
                df_daily.columns = ["날짜", "메시지 수"]
                fig_line = go.Figure(go.Scatter(
                    x=df_daily["날짜"], y=df_daily["메시지 수"],
                    mode="lines+markers",
                    line=dict(color="#36C5F0", width=2),
                    marker=dict(size=5),
                    fill="tozeroy",
                    fillcolor="rgba(54,197,240,0.1)",
                ))
                fig_line.update_layout(
                    height=200,
                    margin=dict(l=0, r=0, t=10, b=0),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#fafafa",
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor="#21262d"),
                )
                st.plotly_chart(fig_line, use_container_width=True, key=f"daily_{ch_id}")

        with tab_heatmap:
            if not messages_df.empty:
                st.plotly_chart(
                    to_heatmap_fig(messages_df, channel_id=ch_id),
                    use_container_width=True,
                    key=f"heatmap_{ch_id}",
                )
            else:
                st.caption("메시지 데이터가 없습니다.")
