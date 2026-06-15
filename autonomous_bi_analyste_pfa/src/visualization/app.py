import streamlit as st
import plotly.express as px
import pandas as pd
import sys, os, time
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langchain_core.messages import HumanMessage
from graph.workflow import app
from config.security import sanitize_question, contains_sql_injection_attempt, rate_limiter, get_client_ip
from evaluation.metrics import init_metrics_db, log_query, save_rating, get_metrics_summary

st.set_page_config(
    page_title="BI Agentique - Olist",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    * { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }

    .main-header {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        padding: 2rem 1.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 8px 32px rgba(15, 52, 96, 0.3);
        position: relative;
        overflow: hidden;
    }
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(102, 126, 234, 0.1) 0%, transparent 70%);
        animation: pulse 4s ease-in-out infinite;
    }
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 0.5; }
        50% { transform: scale(1.1); opacity: 0.8; }
    }
    .main-header h1 {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 700;
        position: relative;
    }
    .main-header p {
        margin: 0.5rem 0 0;
        opacity: 0.85;
        font-size: 1.05rem;
        position: relative;
    }
    .main-header .badge {
        display: inline-block;
        background: rgba(255,255,255,0.15);
        backdrop-filter: blur(4px);
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        margin-top: 0.75rem;
        position: relative;
    }

    .result-card {
        background: white;
        border-radius: 14px;
        padding: 1.5rem;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        border: 1px solid #eef0f4;
        margin-bottom: 1rem;
    }

    .rating-container {
        background: linear-gradient(135deg, #f8f9ff 0%, #f0f4ff 100%);
        border-radius: 16px;
        padding: 2rem;
        border: 2px dashed #d0d7ff;
        margin: 1.5rem 0;
        text-align: center;
        transition: all 0.3s;
    }
    .rating-container:hover {
        border-color: #667eea;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.1);
    }
    .rating-container h3 {
        color: #333;
        margin-bottom: 1rem;
    }

    .star-btn {
        background: none !important;
        border: none !important;
        font-size: 2.2rem !important;
        cursor: pointer;
        transition: all 0.15s;
        padding: 0 !important;
        line-height: 1;
    }
    .star-btn:hover {
        transform: scale(1.2);
    }

    .stButton button {
        border-radius: 10px;
        font-weight: 500;
        transition: all 0.2s;
        height: 2.8rem;
    }
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.12);
    }

    .recommendation-card {
        background: white;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        border-left: 5px solid #667eea;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        margin: 0.8rem 0;
        transition: all 0.2s;
    }
    .recommendation-card:hover {
        transform: translateX(4px);
        box-shadow: 0 4px 16px rgba(0,0,0,0.08);
    }

    .insight-item {
        background: #f0f4ff;
        border-radius: 8px;
        padding: 0.6rem 1rem;
        margin: 0.4rem 0;
        border-left: 3px solid #667eea;
        font-size: 0.95rem;
    }

    [data-testid="stSidebar"] {
        background: #fafbfc;
        border-right: 1px solid #eef0f4;
    }
    [data-testid="stSidebar"] .stMarkdown {
        font-size: 0.9rem;
    }

    .stAlert {
        border-radius: 10px;
    }

    .block-container {
        padding: 1.5rem 2.5rem;
        max-width: 1200px;
    }

    div[data-testid="stExpander"] {
        border-radius: 10px;
        border: 1px solid #eef0f4;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: #f8f9fa;
        padding: 0.3rem;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    .stTabs [aria-selected="true"] {
        background: white;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }

    div[data-testid="stTextInput"] input {
        border-radius: 12px;
        border: 2px solid #eef0f4;
        padding: 0.75rem 1rem;
        font-size: 1rem;
        transition: all 0.2s;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.15);
    }

    .sidebar-agent-item {
        padding: 0.4rem 0.6rem;
        border-radius: 8px;
        transition: background 0.15s;
        font-size: 0.9rem;
    }
    .sidebar-agent-item:hover {
        background: rgba(102, 126, 234, 0.08);
    }

    .stProgress .st-bo {
        background-color: #667eea;
    }

    .feedback-area textarea {
        border-radius: 10px;
        border: 1px solid #eef0f4;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>📊 Autonomous BI Analyst — Olist</h1>
    <p>Multi-agent system: Natural Language → SQL → Analysis → Strategy</p>
    <span class="badge">⚡ Powered by Llama 3.3 70B · LangGraph · Groq</span>
</div>
""", unsafe_allow_html=True)

init_metrics_db()

with st.sidebar:
    st.markdown("### 🧭 Navigation")
    page = st.radio(
        "Go to",
        ["💬 Chat", "📈 Dashboard"],
        label_visibility="collapsed",
        index=0
    )
    st.markdown("---")
    st.caption(f"v1.0 · Olist E-commerce · {time.strftime('%Y')}")

if page == "📈 Dashboard":
    exec(open(os.path.join(os.path.dirname(__file__), "pages", "dashboard.py")).read())
    st.stop()

col_inp, col_btn = st.columns([4, 1])
with col_inp:
    question = st.text_input(
        "🔍 Ask your business question:",
        placeholder="e.g., What is the total revenue per Brazilian state?",
        help="Ask any business question about the Olist e-commerce dataset",
        label_visibility="collapsed"
    )
with col_btn:
    st.write("")
    st.write("")
    analyze_clicked = st.button("🚀 Analyze", type="primary", use_container_width=True)

col_c1, col_c2, _ = st.columns([1, 1, 6])
with col_c1:
    clear_clicked = st.button("🗑️ Clear", use_container_width=True)
with col_c2:
    placeholder = st.empty()

if clear_clicked:
    for key in ["result", "query_id", "rating_given", "question_asked", "selected_rating", "feedback_text"]:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

if analyze_clicked and question:
    sanitized = sanitize_question(question)
    if not sanitized:
        st.error("Invalid question. Please enter a valid question (min 2 characters).")
        st.stop()

    if contains_sql_injection_attempt(sanitized):
        st.error("Your question contains prohibited keywords and was blocked for security.")
        st.stop()

    client_ip = get_client_ip()
    if not rate_limiter.is_allowed(client_ip):
        st.error("Rate limit exceeded. Please wait before sending another request.")
        st.stop()

    start_time = time.time()

    with st.spinner("🤖 Agents are working..."):
        progress_bar = st.progress(0, text="Initializing agents...")

        inputs = {
            "user_question":    sanitized,
            "messages":         [HumanMessage(content=sanitized)],
            "attempts":         0,
            "is_query_valid":   False,
            "error_message":    None,
            "db_schema":        "",
            "sql_query":        "",
            "prompt":           "",
            "execution_result": [],
            "orchestrator_plan": None,
            "analysis_result":   None,
            "strategy_result":   None,
        }

        for i in range(5):
            progress_bar.progress((i + 1) / 5, text=["🧠 Orchestrating...", "🔧 Generating SQL...", "✅ Validating...", "📊 Analyzing...", "💡 Strategizing..."][i])

        result = app.invoke(inputs)
        progress_bar.empty()

    response_time = int((time.time() - start_time) * 1000)

    attempts = result.get("attempts", 0)
    is_valid = result.get("is_query_valid", False)
    error_message = result.get("error_message")
    sql_query = result.get("sql_query", "")
    analysis = result.get("analysis_result", {}) or {}
    raw = result.get("execution_result", [])

    query_id = log_query(
        question=sanitized,
        attempts=attempts,
        is_valid=is_valid,
        error_message=error_message,
        sql_query=sql_query,
        execution_rows=len(raw) if raw else 0,
        analysis_summary=analysis.get("summary", ""),
        response_time_ms=response_time,
    )

    st.session_state["result"] = result
    st.session_state["query_id"] = query_id
    st.session_state["question_asked"] = sanitized
    st.session_state["rating_given"] = False
    st.rerun()

if "result" in st.session_state:
    result = st.session_state["result"]
    query_id = st.session_state["query_id"]

    attempts = result.get("attempts", 0)
    retry_label = f" ({attempts} attempt{'s' if attempts > 1 else ''})" if attempts > 0 else ""

    tabs = st.tabs(["🔧 SQL", "📋 Data", "📈 Visualization", "🔍 Analysis", "💡 Recommendations"])

    sql_query = result.get("sql_query", "")
    raw = result.get("execution_result", [])
    analysis = result.get("analysis_result", {}) or {}
    strategy = result.get("strategy_result", {}) or {}

    with tabs[0]:
        with st.container():
            st.markdown(f"**Generated SQL**{retry_label}")
            if sql_query:
                st.code(sql_query, language="sql", line_numbers=True)
            else:
                st.warning("No SQL query was generated.")

            if not result.get("is_query_valid") and result.get("error_message"):
                st.error(f"⚠️ Last SQL error: {result['error_message']}")

    with tabs[1]:
        if raw and isinstance(raw, list):
            df = pd.DataFrame(raw)
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={col: st.column_config.Column(col) for col in df.columns}
            )
            st.caption(f"📄 {len(df)} row{'s' if len(df) != 1 else ''} returned")
        elif sql_query and not raw:
            st.warning("The SQL query ran but returned no rows.")
        else:
            st.info("No data to display.")

    with tabs[2]:
        if raw and isinstance(raw, list):
            df = pd.DataFrame(raw)
            x_col = analysis.get("chart_x", "")
            y_col = analysis.get("chart_y", "")
            chart_type = analysis.get("recommended_chart", "bar")
            title = analysis.get("chart_title", "Results")

            if x_col in df.columns and y_col in df.columns:
                try:
                    color_seq = px.colors.qualitative.Plotly
                    if chart_type == "line":
                        fig = px.line(df, x=x_col, y=y_col, title=title, markers=True, color_discrete_sequence=color_seq)
                    elif chart_type == "pie":
                        fig = px.pie(df, names=x_col, values=y_col, title=title, color_discrete_sequence=color_seq)
                    elif chart_type == "scatter":
                        fig = px.scatter(df, x=x_col, y=y_col, title=title, trendline="ols", color_discrete_sequence=color_seq)
                    else:
                        fig = px.bar(df, x=x_col, y=y_col, title=title, color=x_col, color_discrete_sequence=color_seq)
                    fig.update_layout(
                        template="plotly_white",
                        hovermode="x unified",
                        title_font=dict(size=16, color="#333"),
                        margin=dict(t=50, l=20, r=20, b=20)
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except Exception:
                    st.info("Could not render the chart with suggested columns.")
            elif x_col or y_col:
                st.info(f"Suggested columns ('{x_col}', '{y_col}') not found in results.")
        else:
            st.info("Run an analysis to see visualizations.")

    with tabs[3]:
        if analysis:
            with st.container():
                st.markdown(
                    f'<div class="result-card">'
                    f'<h4 style="margin: 0 0 0.5rem;">📝 Summary</h4>'
                    f'<p style="color: #444; line-height: 1.6;">{analysis.get("summary", "")}</p>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            if analysis.get("key_insights"):
                st.markdown("#### 💡 Key Insights")
                for insight in analysis.get("key_insights", []):
                    st.markdown(f'<div class="insight-item">• {insight}</div>', unsafe_allow_html=True)

            if analysis.get("anomalies"):
                st.markdown("#### ⚠️ Anomalies Detected")
                for anomaly in analysis.get("anomalies", []):
                    st.warning(f"⚠️ {anomaly}")
        else:
            st.info("No analysis available.")

    with tabs[4]:
        if strategy:
            for rec in strategy.get("recommendations", []):
                priority = rec.get("priority", "")
                icon = {"haute": "🔴", "moyenne": "🟡", "faible": "🟢"}.get(priority, "⚪")
                border_color = {"haute": "#dc3545", "moyenne": "#ffc107", "faible": "#28a745"}.get(priority, "#667eea")
                priority_label = {"haute": "High", "moyenne": "Medium", "faible": "Low"}.get(priority, priority)
                st.markdown(
                    f'<div class="recommendation-card" style="border-left-color: {border_color};">'
                    f'<strong>{icon} {rec.get("title", "")}</strong><br>'
                    f'<span style="color: #555; line-height: 1.5;">{rec.get("detail", "")}</span>'
                    f'<br><span style="font-size: 0.8rem; color: #888;">Priority: {priority_label}</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )
        else:
            st.info("No recommendations available.")

    if not st.session_state.get("rating_given", False):
        st.markdown("---")
        st.markdown('<div class="rating-container">', unsafe_allow_html=True)
        st.markdown("### ⭐ How would you rate this response?")
        st.markdown("Your feedback helps improve the system.")

        if "selected_rating" not in st.session_state:
            st.session_state.selected_rating = 0
        if "feedback_text" not in st.session_state:
            st.session_state.feedback_text = ""

        col_stars = st.columns([1, 1, 1, 1, 1, 2])
        star_labels = ["Terrible", "Poor", "Average", "Good", "Excellent"]
        for i, col in enumerate(col_stars[:5]):
            with col:
                is_active = (i + 1) <= st.session_state.selected_rating
                color = "#ffc107" if is_active else "#d5d5d5"
                hover_color = "#ffd54f"
                btn_label = "★" if is_active else "☆"
                html = f'''
                    <div style="text-align: center;">
                        <button
                            onmouseover="this.style.color='{hover_color}'; this.style.transform='scale(1.2)';"
                            onmouseout="this.style.color='{color}'; this.style.transform='scale(1)';"
                            onclick=""
                            style="background: none; border: none; font-size: 2.5rem;
                                   color: {color}; cursor: pointer; transition: all 0.15s;
                                   padding: 0.2rem; line-height: 1; outline: none;"
                            title="{star_labels[i]}"
                        >{btn_label}</button>
                        <div style="font-size: 0.65rem; color: #999; margin-top: -0.2rem;">
                            {star_labels[i]}
                        </div>
                    </div>
                '''
                st.markdown(html, unsafe_allow_html=True)
                if st.button(
                    "★" if is_active else "☆",
                    key=f"star_{query_id}_{i}",
                    help=star_labels[i],
                    use_container_width=True,
                ):
                    st.session_state.selected_rating = i + 1
                    st.rerun()

        feedback = st.text_area(
            "Optional feedback:",
            placeholder="What did you like or what could be improved?",
            key=f"feedback_input_{query_id}",
            label_visibility="visible",
            help="Your feedback helps us improve the system."
        )

        st.markdown("<br>", unsafe_allow_html=True)
        submit_disabled = st.session_state.selected_rating == 0
        if st.button("⭐ Submit Rating", type="primary", disabled=submit_disabled, use_container_width=True):
            save_rating(query_id, st.session_state.selected_rating, feedback or "")
            st.session_state["rating_given"] = True
            if "selected_rating" in st.session_state:
                del st.session_state.selected_rating
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.get("rating_given", False):
        st.markdown("---")
        st.markdown(
            '<div class="rating-container" style="background: #e8f5e9; border-color: #28a745; border-style: solid;">'
            '✅ <strong>Thank you for your feedback!</strong>'
            '</div>',
            unsafe_allow_html=True
        )
