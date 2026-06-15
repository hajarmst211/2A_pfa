# Autonomous BI Analyst — Olist E-commerce

> **Multi-agent autonomous BI system** powered by LangGraph + Llama 3.3 70B (via Groq). Ask business questions in natural language and get back SQL, statistical analysis, interactive visualizations, and strategic recommendations.

---

## Architecture Overview

A **LangGraph state machine** orchestrates 4 specialized AI agents with a self-correcting SQL generation loop:

```
User Question
    ↓
[Agent 0: Orchestrator]  ──  Reformulates & plans the analysis
    ↓
[Agent 1: Data Engineer] ──  Generates → Validates → Double-checks → Executes SQL
    ↓
[Agent 2: Analyst]       ──  Statistical analysis + chart suggestions
    ↓
[Agent 3: Strategist]    ──  Business recommendations with priority
    ↓
Response (SQL + Data + Chart + Analysis + Strategy)
    ↓
User Rating (1-5 stars + feedback) → Logged to metrics DB
```

---

## Project Structure

```
├── .env                          # API keys (GROQ)
├── .gitignore
├── requirements.txt              # Python dependencies
├── olist.db                      # SQLite database (Olist e-commerce ~100k orders)
├── metrics.db                    # Evaluation metrics database (auto-created)
├── import_olist_sqlite.py        # CSV → SQLite import script
├── test_run.py                   # CLI test runner (without Streamlit)
├── data/                         # 9 Olist CSV datasets
│   ├── olist_orders_dataset.csv
│   ├── olist_customers_dataset.csv
│   ├── olist_order_items_dataset.csv
│   ├── olist_order_payments_dataset.csv
│   ├── olist_order_reviews_dataset.csv
│   ├── olist_products_dataset.csv
│   ├── olist_sellers_dataset.csv
│   ├── olist_geolocation_dataset.csv
│   └── product_category_name_translation.csv
└── src/
    ├── config/
    │   ├── llm_config.py         # LLM model config (Groq / Llama 3.3 70B)
    │   ├── paths.py              # File path helpers (prompts, DB)
    │   └── security.py           # Input sanitization, rate limiting, SQL injection prevention,
    │                             #   error sanitization, read-only SQL enforcement
    ├── database/
    │   ├── connection.py         # DB connection, query execution, schema inspection, EXPLAIN validation
    │   ├── setupdb.py            # Legacy sample DB setup (not used by main app)
    │   └── create_db_from_csv.py # CSV import utility
    ├── agents/
    │   ├── orchestrator.py       # Agent 0: Plans & reformulates the question
    │   ├── sql_generator.py      # Agent 1: Standalone SQL generator (alternative, not in workflow)
    │   ├── analyst.py            # Agent 2: Statistical analysis of query results
    │   └── strategist.py         # Agent 3: Business strategy recommendations
    ├── graph/
    │   ├── state.py              # LangGraph state definition (QueryAgentState)
    │   └── workflow.py           # LangGraph workflow graph (8 nodes, 2 conditional edges)
    ├── nodes/
    │   ├── generation_nodes.py   # SQL generation, validation, double-check, execution, retry logic
    │   └── analysis_nodes.py     # Orchestration, analysis, strategy node wrappers
    ├── prompts/
    │   ├── sql_generation_prompt.md   # System prompt for SQL generation
    │   └── double_check_query.md      # SQL semantic validation (used in workflow)
    ├── evaluation/
    │   ├── __init__.py
    │   └── metrics.py            # Metrics DB: query logging, ratings, sessions, trend analytics
    └── visualization/
        ├── app.py                # Main Streamlit app (chat + rating UI)
        └── pages/
            └── dashboard.py      # Evaluation metrics dashboard with 5+ interactive charts
```

---

## Agents

### Agent 0: Orchestrator (`src/agents/orchestrator.py`)
- Receives the user's natural language question
- Reformulates it for downstream agents
- Outputs a JSON plan: `needs_sql`, `needs_analysis`, `needs_strategy`, `reformulated_question`, `analysis_focus`
- Prompt: Custom French prompt optimized for Olist e-commerce domain

### Agent 1: Data Engineer (`src/nodes/generation_nodes.py`)
- Generates SQLite queries from natural language + database schema
- **4-layer validation pipeline:**
  1. **Syntax**: Must contain `SELECT` and end with `;`
  2. **Safety**: Read-only `SELECT`/`WITH` only (blocks writes, DDL, DML)
  3. **Semantic**: `EXPLAIN` query verification
  4. **Execution**: Live run with error checking
- **LLM double-check**: An additional semantic review catches subtle SQL mistakes (NULL handling, JOIN issues, type mismatches)
- **Self-correction loop**: Up to 5 retries with error feedback to the LLM
- Falls back gracefully on repeated failures

### Agent 2: Analyst (`src/agents/analyst.py`)
- Receives a statistical summary of query results (not raw rows)
- Uses `pandas.describe()` to reduce token usage and improve analysis quality
- Produces: `summary`, `key_insights`, `anomalies`, `recommended_chart`, `chart_x`, `chart_y`, `chart_title`
- Supports chart types: bar, line, pie, scatter

### Agent 3: Strategist (`src/agents/strategist.py`)
- Takes the analyst's output and produces business recommendations
- Each recommendation: `title`, `detail`, `priority` (haute/moyenne/faible)
- Structured JSON for consistent rendering
- Focus: actionable, data-driven business insights

---

## LangGraph Workflow

The workflow graph has **8 nodes** and **2 conditional edges**:

```
START → orchestrate → get_schema → generate_query → validate_query
                                                       ↓
                                            ┌──────────────────┐
                                            │  is_valid?        │
                                            │  + attempts < 5   │ → generate_query (retry)
                                            │  is_valid?        │
                                            │  + attempts >= 5  │ → execute_query (forced)
                                            │  is_valid = true  │ → double_check
                                            └──────────────────┘
                                                       ↓
                                            ┌──────────────────┐
                                            │  SQL unchanged?   │ → execute_query
                                            │  SQL rewritten?   │ → generate_query (re-validate)
                                            └──────────────────┘
                                                       ↓
                                              execute_query → analyze → strategize → END
```

---

## Security Measures (`src/config/security.py`)

The system implements **7 layers of security**:

| Layer | Measure | Description |
|-------|---------|-------------|
| 1 | **Input Sanitization** | Strips whitespace, enforces 2–1000 char length |
| 2 | **SQL Injection Prevention** | Blocks user questions containing DML/DDL keywords (DROP, DELETE, INSERT, etc.) |
| 3 | **Read-Only SQL Enforcement** | `is_safe_select_query()` ensures generated SQL is `SELECT`/`WITH` only — blocks any write or DDL operation |
| 4 | **Rate Limiting** | Per-IP sliding window: max 20 requests per 60 seconds |
| 5 | **Error Message Sanitization** | `sanitize_error_message()` strips sensitive info from SQL errors (table schemas, file paths) |
| 6 | **LLM Double-Check** | Second LLM pass on generated SQL checks for semantic errors (NULL handling, JOIN correctness, type mismatches) |
| 7 | **LLM Request Timeout** | 60-second timeout on all LLM calls |

---

## Evaluation Metrics (`src/evaluation/metrics.py`)

Every user interaction is logged to `metrics.db` with:

**Database tables:**
- **queries**: timestamp, question, SQL generated, attempts, validity, error, execution rows, analysis summary, response time
- **ratings**: 1–5 star rating per query with optional text feedback (FK to queries)
- **sessions**: session tracking with start/end time and query count

**Aggregated metrics computed:**
- Total / valid / invalid queries + valid rate %
- Average / min / max rating + distribution (per star)
- Average attempts per query
- Average response time
- Top 10 most asked questions

**Trend analytics:**
- Response time trend over time (daily avg)
- Daily query volume (valid vs invalid)
- Success rate trend (% over time)
- Rating trend over time

---

## Dashboard (`src/visualization/pages/dashboard.py`)

A dedicated Streamlit page accessible from the sidebar with **4 trend tabs** and **3 data sections**:

### KPI Cards (top row)
- Total Queries | Valid SQL % | Avg Rating | Avg Attempts | Avg Response Time

### Trend Tabs
| Tab | Content |
|-----|---------|
| **Validity** | Success rate line chart (with fill), validity pie chart, attempts gauge |
| **Ratings** | Rating distribution bar chart, rating trend line, rated query count, min/max stats |
| **Response Time** | Daily avg response time line chart, overall/best/worst stats |
| **Daily Volume** | Grouped bar chart — valid vs invalid queries per day |

### Bottom Sections
- **Most Asked Questions** — horizontal bar chart (top 10)
- **Query History** — full data table with star ratings, feedback column, CSV export

---

## Streamlit App (`src/visualization/app.py`)

Features:
- **Chat interface**: Text input with "Analyze" button and progress indicator
- **Tabbed results** (5 tabs):
  - **SQL**: Generated SQL with line numbers, attempt count, error messages
  - **Data**: Query results as interactive DataFrame with row count
  - **Visualization**: Interactive Plotly chart (bar/line/pie/scatter based on analyst recommendation)
  - **Analysis**: Summary card, key insights, anomaly warnings
  - **Recommendations**: Styled priority cards (red/yellow/green) with hover effects
- **Rating widget**: 5-star clickable rating with optional text feedback
- **Sidebar**: Navigation (Chat/Dashboard), agent descriptions, security info
- **Progress indicator**: Animated progress during agent processing
- **Modern UI**: Gradient header, smooth animations, responsive design

---

## How to Run

### Prerequisites
- Python 3.12+
- Groq API key (set in `.env`)

### Setup
```bash
git clone <repo-url>
cd autonomous_bi_analyste_pfa
pip install -r requirements.txt
```

### Environment Variables
Create a `.env` file in the project root:
```env
GROQ_API_KEY=gsk_your_key_here
```

### Run Streamlit App
```bash
streamlit run src/visualization/app.py
```

### Run CLI Tests
```bash
python test_run.py                          # Default question
python test_run.py --all                    # Run 3 test questions
python test_run.py --question "Your Q here" # Custom question
```

---

## Dataset: Olist Brazilian E-commerce

9 tables covering ~100k orders from 2016–2018:

| Table | Records | Description |
|-------|---------|-------------|
| `orders` | ~99k | Order details, status, timestamps |
| `customers` | ~99k | Customer city, state, zip code |
| `order_items` | ~113k | Items per order, price, freight |
| `products` | ~33k | Product category, dimensions |
| `payments` | ~104k | Payment type, installments, value |
| `reviews` | ~99k | Review score, comments |
| `sellers` | ~3k | Seller city, state |
| `geolocation` | ~1M | Lat/lon data |
| `category_translation` | 73 | Portuguese ↔ English category names |

---

## Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3.12** | Runtime |
| **LangGraph 0.1.17** | Stateful agent orchestration with conditional edges |
| **LangChain 0.2.11** | LLM framework, prompt templates |
| **Groq API / Llama 3.3 70B** | High-speed LLM inference |
| **Streamlit 1.37** | Web UI with custom CSS |
| **SQLite + SQLAlchemy** | Database + ORM |
| **Pandas + NumPy** | Data analysis |
| **Plotly** | Interactive visualizations |
| **Pydantic** | Data validation |

---

## Contact & Contributions

This project was developed as a PFA (Projet de Fin d'Année) at RIM. For questions, suggestions, or contributions, please open an issue on the repository.
