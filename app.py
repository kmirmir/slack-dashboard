import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from PIL import Image as _Image
st.set_page_config(
    page_title="Slack 협업 분석 대시보드",
    page_icon=_Image.open("data/icon.png"),
    layout="wide",
)

from components.sidebar import render_sidebar
from agents import orchestrator
import db.postgres as postgres

if "db_initialized" not in st.session_state:
    try:
        postgres.init_tables()
        st.session_state["db_initialized"] = True
    except Exception:
        st.session_state["db_initialized"] = False

params = render_sidebar()

st.title("📊 Slack 협업 분석 대시보드")
st.caption("Slack 워크스페이스의 커뮤니케이션 패턴을 분석합니다.")

if params:
    with st.status("분석 중...", expanded=True) as status:
        st.write("📡 Slack 데이터 수집 중...")
        try:
            result = orchestrator.run(params, status)
            status.update(label="분석 완료!", state="complete", expanded=False)
        except Exception as e:
            status.update(label="오류 발생", state="error", expanded=True)
            st.error(f"분석 실패: {e}")
            st.stop()

if "analysis_result" not in st.session_state:
    st.info("👈 사이드바에서 분석 기간과 채널을 선택한 뒤 **분석 실행**을 눌러주세요.")
    st.stop()

result = st.session_state["analysis_result"]
stats  = result["stats"]
graph  = result["graph"]
insights = result["insights"]

# 상단 요약 메트릭
total_messages = sum(s["message_count"] for s in stats.values())
total_users    = graph.number_of_nodes()
total_channels = len(stats)
total_edges    = graph.number_of_edges()

c1, c2, c3, c4 = st.columns(4)
c1.metric("총 메시지",   f"{total_messages:,}건")
c2.metric("활성 사용자", f"{total_users:,}명")
c3.metric("분석 채널",   f"{total_channels:,}개")
c4.metric("협업 연결",   f"{total_edges:,}쌍")

st.divider()

# 인사이트
st.subheader("💡 주요 인사이트")
if insights:
    for insight in insights:
        st.info(insight)
else:
    st.write("인사이트를 생성할 데이터가 부족합니다.")

st.divider()

# 페이지 안내
st.subheader("📂 상세 분석")
col1, col2, col3 = st.columns(3)
with col1:
    st.page_link("pages/1_채널_활동량.py", label="📈 채널별 활동량", icon="📈")
    st.caption("채널별 메시지 수, 활성 사용자, 시간대별 패턴")
with col2:
    st.page_link("pages/2_협업_그래프.py", label="🕸️ 협업 네트워크", icon="🕸️")
    st.caption("사용자 간 협업 강도 네트워크 시각화")
with col3:
    st.page_link("pages/3_연관성_분석.py", label="🔗 연관성 클러스터", icon="🔗")
    st.caption("업무 연관성 클러스터 및 고립 구성원 탐지")
