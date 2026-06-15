import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from evaluation.metrics import (
    get_metrics_summary, get_all_queries, get_response_time_trend,
    get_daily_query_volume, get_success_rate_trend, get_avg_rating_trend,
    get_recent_queries
)

st.markdown("""
<style>
    .dashboard-metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 1.2rem;
        box-shadow: 0 4px 16px rgba(102, 126, 234, 0.25);
        text-align: center;
        color: white;
    }
    .dashboard-metric-card .value {
        font-size: 2rem;
        font-weight: 700;
    }
    .dashboard-metric-card .label {
        font-size: 0.8rem;
        opacity: 0.85;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 0.2rem;
    }
    .dashboard-section-title {
        margin: 1.5rem 0 1rem;
        font-weight: 600;
        color: #333;
        border-bottom: 2px solid #667eea;
        padding-bottom: 0.4rem;
    }
    .dashboard-stat-card {
        background: white;
        border-radius: 10px;
        padding: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border: 1px solid #e9ecef;
        text-align: center;
    }
    .dashboard-stat-card .value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #667eea;
    }
    .dashboard-stat-card .label {
        font-size: 0.75rem;
        color: #6c757d;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("# 📈 Evaluation Dashboard")
st.markdown("Monitor system performance, user ratings, and usage metrics in real time.")

metrics = get_metrics_summary()

cols = st.columns(5)
for col, (emoji, label, value) in zip(cols, [
    ("📊", "Total Queries", metrics["total_queries"]),
    ("✅", "Valid SQL", f'{metrics["valid_rate"]}%'),
    ("⭐", "Avg Rating", f'{metrics["avg_rating"]} / 5'),
    ("🔄", "Avg Attempts", metrics["avg_attempts"]),
    ("⚡", "Avg Response", f'{metrics["avg_response_time_ms"]:.0f} ms'),
]):
    with col:
        st.markdown(
            f'<div class="dashboard-metric-card">'
            f'<div style="font-size: 1.5rem;">{emoji}</div>'
            f'<div class="value">{value}</div>'
            f'<div class="label">{label}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

st.markdown("---")

trend_tabs = st.tabs(["📊 Validity", "⭐ Ratings", "⚡ Response Time", "📈 Daily Volume"])

with trend_tabs[0]:
    st.markdown('<div class="dashboard-section-title">Validity & Success Rate Over Time</div>', unsafe_allow_html=True)
    success_trend = get_success_rate_trend()
    if success_trend:
        trend_df = pd.DataFrame(success_trend)
        fig = px.line(
            trend_df, x="day", y="success_rate",
            markers=True, title="SQL Success Rate (%) per Day",
            labels={"day": "Date", "success_rate": "Success Rate (%)"},
            color_discrete_sequence=["#28a745"]
        )
        fig.update_layout(template="plotly_white", height=300, hovermode="x unified")
        fig.update_traces(fill="tozeroy", fillcolor="rgba(40, 167, 69, 0.1)")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data yet. Run some queries to see trends.")

    col1, col2 = st.columns(2)
    with col1:
        valid_invalid = pd.DataFrame({
            "Status": ["Valid ✅", "Invalid ❌"],
            "Count": [metrics["valid_queries"], metrics["invalid_queries"]],
        })
        fig = px.pie(
            valid_invalid, values="Count", names="Status",
            color_discrete_sequence=["#28a745", "#dc3545"],
            hole=0.5
        )
        fig.update_layout(template="plotly_white", height=300, title="Overall Query Validity")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        if metrics["avg_attempts"] > 0:
            attempts_data = pd.DataFrame({
                "Metric": ["Avg Attempts", "Total Queries"],
                "Value": [metrics["avg_attempts"], metrics["total_queries"]]
            })
            fig = go.Figure()
            fig.add_trace(go.Indicator(
                mode="number+gauge",
                value=metrics["avg_attempts"],
                title={"text": "Avg Attempts per Query"},
                gauge={"axis": {"range": [0, max(5, metrics["avg_attempts"] + 1)]},
                       "bar": {"color": "#667eea"}}
            ))
            fig.update_layout(template="plotly_white", height=300)
            st.plotly_chart(fig, use_container_width=True)

with trend_tabs[1]:
    st.markdown('<div class="dashboard-section-title">Rating Analytics</div>', unsafe_allow_html=True)
    dist = metrics["rating_distribution"]
    if dist:
        rating_df = pd.DataFrame({
            "Rating": [int(k) for k in dist.keys()],
            "Count": list(dist.values()),
        })
        rating_df["Stars"] = rating_df["Rating"].apply(lambda x: "★" * x + "☆" * (5 - x))

        col_l, col_r = st.columns(2)
        with col_l:
            fig = px.bar(
                rating_df, x="Rating", y="Count",
                text="Count", color="Count",
                color_continuous_scale="blues",
                title="Rating Distribution"
            )
            fig.update_layout(template="plotly_white", height=320, xaxis=dict(dtick=1))
            st.plotly_chart(fig, use_container_width=True)

        with col_r:
            st.markdown(
                f'<div class="dashboard-stat-card"><div class="value">{metrics["avg_rating"]}</div>'
                f'<div class="label">Average Rating</div></div>',
                unsafe_allow_html=True
            )
            st.markdown(
                f'<div class="dashboard-stat-card"><div class="value">{metrics["rated_queries"]}</div>'
                f'<div class="label">Rated Queries</div></div>',
                unsafe_allow_html=True
            )
            rating_trend = get_avg_rating_trend()
            if rating_trend:
                rt_df = pd.DataFrame(rating_trend)
                fig = px.line(
                    rt_df, x="day", y="avg_rating",
                    markers=True, title="Rating Trend Over Time",
                    labels={"day": "Date", "avg_rating": "Avg Rating"},
                    range_y=[1, 5],
                    color_discrete_sequence=["#ffc107"]
                )
                fig.update_layout(template="plotly_white", height=250, hovermode="x unified")
                fig.update_traces(fill="tozeroy", fillcolor="rgba(255, 193, 7, 0.1)")
                st.plotly_chart(fig, use_container_width=True)

            st.markdown("### Quick Stats")
            st.markdown(f"- **Min Rating:** {metrics['min_rating']} / 5")
            st.markdown(f"- **Max Rating:** {metrics['max_rating']} / 5")
    else:
        st.info("No ratings yet. Ratings will appear here after users rate responses.")

with trend_tabs[2]:
    st.markdown('<div class="dashboard-section-title">Response Time Analytics</div>', unsafe_allow_html=True)
    rt_trend = get_response_time_trend()
    if rt_trend:
        rt_df = pd.DataFrame(rt_trend)
        fig = px.line(
            rt_df, x="day", y="avg_time_ms",
            markers=True, title="Average Response Time per Day (ms)",
            labels={"day": "Date", "avg_time_ms": "Avg Time (ms)"},
            color_discrete_sequence=["#fd7e14"]
        )
        fig.update_layout(template="plotly_white", height=350, hovermode="x unified")
        fig.update_traces(fill="tozeroy", fillcolor="rgba(253, 126, 20, 0.1)")
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        avg_rt = rt_df["avg_time_ms"].mean()
        min_rt = rt_df["avg_time_ms"].min()
        max_rt = rt_df["avg_time_ms"].max()
        for col, (emoji, label, val) in zip([col1, col2, col3], [
            ("⏱️", "Overall Avg", f"{avg_rt:.0f} ms"),
            ("⚡", "Best", f"{min_rt:.0f} ms"),
            ("🐌", "Worst", f"{max_rt:.0f} ms"),
        ]):
            with col:
                st.markdown(
                    f'<div class="dashboard-stat-card"><div class="value">{val}</div>'
                    f'<div class="label">{label}</div></div>',
                    unsafe_allow_html=True
                )
    else:
        st.info("No data yet. Run some queries to see response time trends.")

with trend_tabs[3]:
    st.markdown('<div class="dashboard-section-title">Daily Query Volume</div>', unsafe_allow_html=True)
    daily_vol = get_daily_query_volume()
    if daily_vol:
        dv_df = pd.DataFrame(daily_vol)
        fig = px.bar(
            dv_df, x="day", y=["valid", "invalid"],
            title="Queries per Day (Valid vs Invalid)",
            labels={"day": "Date", "value": "Count", "variable": "Status"},
            color_discrete_map={"valid": "#28a745", "invalid": "#dc3545"},
            barmode="group"
        )
        fig.update_layout(template="plotly_white", height=350, hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No data yet. Run some queries to see daily volume.")

st.markdown("---")

st.markdown('<div class="dashboard-section-title">🏆 Most Asked Questions</div>', unsafe_allow_html=True)
top_q = metrics["top_questions"]
if top_q:
    top_df = pd.DataFrame(top_q)
    fig = px.bar(
        top_df, x="count", y="question", orientation="h",
        color="count", color_continuous_scale="viridis",
        text_auto=True,
        labels={"count": "Times Asked", "question": ""}
    )
    fig.update_layout(
        template="plotly_white", height=400,
        yaxis={"categoryorder": "total ascending"},
        xaxis_title="Times Asked",
        margin=dict(l=20, r=20, t=30, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No questions recorded yet.")

st.markdown("---")

st.markdown('<div class="dashboard-section-title">📋 Query History</div>', unsafe_allow_html=True)
queries = get_recent_queries(100)
if queries:
    df = pd.DataFrame(queries)
    display_cols = {
        "timestamp": "Time",
        "question": "Question",
        "is_valid": "Valid",
        "attempts": "Attempts",
        "execution_rows": "Rows",
        "response_time_ms": "Time (ms)",
        "rating": "Rating",
        "feedback": "Feedback",
    }
    existing_cols = [c for c in display_cols if c in df.columns]
    display_df = df[existing_cols].copy()
    display_df.columns = [display_cols[c] for c in existing_cols]
    display_df["Valid"] = display_df["Valid"].apply(lambda x: "✅" if x else "❌")
    display_df["Rating"] = display_df["Rating"].apply(
        lambda x: f"{'★' * int(x)}{'☆' * (5 - int(x))}" if pd.notna(x) else "—"
    )
    display_df["Time"] = pd.to_datetime(display_df["Time"]).dt.strftime("%b %d, %H:%M")
    display_df["Feedback"] = display_df["Feedback"].fillna("—")

    st.dataframe(display_df, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Download CSV",
        csv,
        "bi_metrics_export.csv",
        "text/csv",
        use_container_width=True
    )
else:
    st.info("No queries recorded yet. Start asking questions to see history here.")
