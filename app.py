"""
My Side-Hustle Tracker (마이 사이드허슬 트래커)
부업 수입 분석 - Streamlit 단일 화면 앱
"""

from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from constants import CURRENCY_SYMBOLS
from data_manager import (
    add_earning,
    add_platform,
    delete_earning,
    delete_platform,
    get_earnings_df,
    get_monthly_summary,
    get_monthly_trend,
    get_platform_breakdown,
    get_platform_names,
    load_platforms,
)

TRANSPARENT_BG = "rgba(0,0,0,0)"
CHART_FONT = {"family": "Noto Sans KR, sans-serif"}

# ─── 페이지 설정 ──────────────────────────────────────────────

st.set_page_config(
    page_title="My Side-Hustle Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── 커스텀 CSS ──────────────────────────────────────────────

st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        color: white;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    .metric-card h3 { margin: 0; font-size: 0.9rem; opacity: 0.9; }
    .metric-card h1 { margin: 0.3rem 0 0 0; font-size: 2.2rem; }
    .platform-card {
        border: 1px solid #e0e0e0;
        border-radius: 0.8rem;
        padding: 1rem;
        margin-bottom: 0.5rem;
        transition: all 0.3s;
    }
    .platform-card:hover {
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    div[data-testid="stSidebar"] .stMarkdown { color: #e0e0e0; }
</style>
""", unsafe_allow_html=True)


# ─── 사이드바 ──────────────────────────────────────────────────

def _render_platform_manager():
    """사이드바 플랫폼 관리 (추가·삭제)"""
    with st.expander("🏢 플랫폼 관리", expanded=False):
        with st.form("add_platform_form", clear_on_submit=True):
            new_name = st.text_input("플랫폼 이름", key="new_platform_name")
            new_currency = st.selectbox("통화", ["KRW", "USD"], key="new_platform_currency")
            submitted = st.form_submit_button("➕ 추가", use_container_width=True)
            if submitted and new_name:
                if add_platform(new_name, new_currency):
                    st.success(f"'{new_name}' 추가됨")
                    st.rerun()
                else:
                    st.error("이미 존재하는 플랫폼입니다.")

        st.markdown("---")
        for p in load_platforms():
            symbol = CURRENCY_SYMBOLS.get(p.get("currency", "KRW"), "₩")
            pid = p["id"]
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(f"**{p['name']}** ({symbol})")
            with c2:
                if st.button("🗑️", key=f"del_platform_{pid}"):
                    delete_platform(pid)
                    st.rerun()


def _render_income_input():
    """사이드바 수입 입력 폼"""
    with st.expander("📝 수입 입력", expanded=True):
        platform_names = get_platform_names()
        with st.form("earning_form", clear_on_submit=True):
            selected_platform = st.selectbox(
                "플랫폼", platform_names, key="input_platform",
            )
            amount = st.number_input(
                "금액 (원)", min_value=0.0, step=100.0, format="%.0f",
                key="input_amount",
            )
            record_date = st.date_input(
                "수익 발생일", datetime.now(), key="input_date",
            )
            memo = st.text_area(
                "메모 (선택)", placeholder="메모를 입력하세요", key="input_memo",
            )
            submitted = st.form_submit_button("💾 저장", use_container_width=True)
            if submitted and amount > 0:
                add_earning(
                    platform_name=selected_platform,
                    amount=amount,
                    record_date=record_date.strftime("%Y-%m-%d"),
                    memo=memo,
                )
                st.success(f"✅ {selected_platform} - ₩{amount:,.0f} 저장됨")
                st.rerun()
            elif submitted and amount <= 0:
                st.error("금액은 0보다 커야 합니다.")


def render_sidebar():
    with st.sidebar:
        st.markdown("## 💰 Side-Hustle Tracker")
        st.markdown("---")

        now = datetime.now()
        col1, col2 = st.columns(2)
        with col1:
            selected_year = st.selectbox(
                "연도", range(2024, now.year + 2), index=now.year - 2024,
                key="sidebar_year",
            )
        with col2:
            selected_month = st.selectbox(
                "월", range(1, 13), index=now.month - 1,
                format_func=lambda x: f"{x}월",
                key="sidebar_month",
            )

        st.markdown("---")
        _render_income_input()
        _render_platform_manager()

        st.markdown("---")
        st.caption("v2.0 · 수입 분석 · JSON 기반 로컬 저장")

    return selected_year, selected_month


# ─── 메인 패널 ────────────────────────────────────────────────

def _render_total(year: int, month: int):
    """① 이번 달 총액 큰 숫자"""
    summary = get_monthly_summary(year, month)
    st.markdown(f"""
    <div class="metric-card">
        <h3>📈 {year}년 {month}월 총액</h3>
        <h1>₩{summary['total']:,.0f}</h1>
    </div>
    """, unsafe_allow_html=True)
    st.caption(f"총 {summary['count']}건")


def _render_breakdown(year: int, month: int):
    """② 플랫폼별 순위 막대"""
    st.markdown("### 🏆 플랫폼별 순위")
    breakdown = get_platform_breakdown(year, month)
    if breakdown.empty:
        st.info(f"{year}년 {month}월 데이터가 없습니다.")
        return

    fig = px.bar(
        breakdown, x="amount", y="platform_name",
        orientation="h",
        color_discrete_sequence=["#667eea"],
    )
    fig.update_layout(
        plot_bgcolor=TRANSPARENT_BG,
        paper_bgcolor=TRANSPARENT_BG,
        xaxis_title="금액 (원)",
        yaxis_title="",
        yaxis={"categoryorder": "total ascending"},
        font=CHART_FONT,
    )
    st.plotly_chart(fig, use_container_width=True)


def _render_trend(year: int, month: int):
    """③ 최근 6개월 추이"""
    st.markdown("### 📊 최근 6개월 추이")
    trend = get_monthly_trend(year, month)
    if trend.empty:
        st.info("추이를 표시할 데이터가 없습니다.")
        return

    fig = px.line(
        trend, x="month", y="total",
        markers=True,
        color_discrete_sequence=["#764ba2"],
    )
    fig.update_layout(
        plot_bgcolor=TRANSPARENT_BG,
        paper_bgcolor=TRANSPARENT_BG,
        xaxis_title="월",
        yaxis_title="금액 (원)",
        font=CHART_FONT,
    )
    st.plotly_chart(fig, use_container_width=True)


def _render_history(year: int, month: int):
    """내역 조회 (접이식 보조 영역)"""
    with st.expander("📋 내역 조회", expanded=False):
        df = get_earnings_df()
        if df.empty:
            st.info("등록된 수익 데이터가 없습니다.")
            return

        mask = (df["record_date"].dt.year == year) & (df["record_date"].dt.month == month)
        monthly = df[mask].sort_values("record_date", ascending=False)

        if monthly.empty:
            st.info(f"{year}년 {month}월 데이터가 없습니다.")
            return

        st.markdown(
            f"**총 {len(monthly)}건** | 합계: **₩{monthly['amount'].sum():,.0f}**"
        )
        st.markdown("---")

        for _, row in monthly.iterrows():
            eid = row["id"]
            date_str = (
                row["record_date"].strftime("%Y-%m-%d")
                if pd.notna(row["record_date"]) else "-"
            )
            c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
            with c1:
                st.markdown(f"📅 {date_str}")
            with c2:
                st.markdown(f"🏢 {row['platform_name']}")
            with c3:
                st.markdown(f"💰 **₩{row['amount']:,.0f}**")
            with c4:
                if st.button("🗑️", key=f"del_{eid}"):
                    delete_earning(eid)
                    st.rerun()
            if row.get("memo"):
                st.caption(f"   📝 {row['memo']}")
            st.markdown("---")


# ─── 메인 ──────────────────────────────────────────────────────

def render_main(year: int, month: int):
    st.markdown("## 💰 부수입 분석")
    _render_total(year, month)
    st.markdown("---")
    _render_breakdown(year, month)
    st.markdown("---")
    _render_trend(year, month)
    st.markdown("---")
    _render_history(year, month)


def main():
    year, month = render_sidebar()
    render_main(year, month)


if __name__ == "__main__":
    main()
