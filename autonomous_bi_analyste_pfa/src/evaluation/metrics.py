import sqlite3
import os
import json
from datetime import datetime
from typing import Optional, List, Dict


METRICS_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "metrics.db"
)


def _get_connection():
    conn = sqlite3.connect(METRICS_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_metrics_db():
    conn = _get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS queries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            question TEXT NOT NULL,
            attempts INTEGER DEFAULT 0,
            is_valid INTEGER DEFAULT 0,
            error_message TEXT,
            sql_query TEXT,
            execution_rows INTEGER DEFAULT 0,
            analysis_summary TEXT,
            response_time_ms INTEGER
        );

        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query_id INTEGER NOT NULL,
            rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
            feedback TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (query_id) REFERENCES queries(id)
        );

        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL UNIQUE,
            start_time TEXT NOT NULL,
            end_time TEXT,
            query_count INTEGER DEFAULT 0
        );
    """)
    conn.commit()
    conn.close()


def log_query(
    question: str,
    attempts: int = 0,
    is_valid: bool = False,
    error_message: Optional[str] = None,
    sql_query: Optional[str] = None,
    execution_rows: int = 0,
    analysis_summary: Optional[str] = None,
    response_time_ms: Optional[int] = None,
) -> int:
    conn = _get_connection()
    cursor = conn.execute(
        """INSERT INTO queries
           (timestamp, question, attempts, is_valid, error_message,
            sql_query, execution_rows, analysis_summary, response_time_ms)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            datetime.now().isoformat(),
            question,
            attempts,
            1 if is_valid else 0,
            error_message,
            sql_query,
            execution_rows,
            analysis_summary,
            response_time_ms,
        )
    )
    query_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return query_id


def save_rating(query_id: int, rating: int, feedback: Optional[str] = None):
    conn = _get_connection()
    conn.execute(
        """INSERT INTO ratings (query_id, rating, feedback, timestamp)
           VALUES (?, ?, ?, ?)""",
        (query_id, rating, feedback, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()


def get_all_queries() -> List[Dict]:
    conn = _get_connection()
    rows = conn.execute(
        """SELECT q.*, r.rating, r.feedback
           FROM queries q
           LEFT JOIN ratings r ON r.query_id = q.id
           ORDER BY q.timestamp DESC"""
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_metrics_summary() -> Dict:
    conn = _get_connection()
    total = conn.execute("SELECT COUNT(*) FROM queries").fetchone()[0]
    valid = conn.execute("SELECT COUNT(*) FROM queries WHERE is_valid = 1").fetchone()[0]
    invalid = conn.execute("SELECT COUNT(*) FROM queries WHERE is_valid = 0").fetchone()[0]
    rated = conn.execute("SELECT COUNT(*) FROM ratings").fetchone()[0]

    rating_stats = conn.execute(
        "SELECT AVG(rating) as avg, MIN(rating) as min, MAX(rating) as max FROM ratings"
    ).fetchone()
    avg_rating = rating_stats[0] or 0
    min_rating = rating_stats[1] or 0
    max_rating = rating_stats[2] or 0

    rating_dist = conn.execute(
        "SELECT rating, COUNT(*) as cnt FROM ratings GROUP BY rating ORDER BY rating"
    ).fetchall()

    avg_attempts = conn.execute("SELECT AVG(attempts) FROM queries").fetchone()[0] or 0
    avg_response = conn.execute("SELECT AVG(response_time_ms) FROM queries WHERE response_time_ms IS NOT NULL").fetchone()[0] or 0
    total_rows = conn.execute("SELECT SUM(execution_rows) FROM queries").fetchone()[0] or 0

    top_questions = conn.execute(
        "SELECT question, COUNT(*) as cnt FROM queries GROUP BY question ORDER BY cnt DESC LIMIT 10"
    ).fetchall()

    conn.close()

    return {
        "total_queries": total,
        "valid_queries": valid,
        "invalid_queries": invalid,
        "valid_rate": round((valid / total * 100) if total > 0 else 0, 1),
        "rated_queries": rated,
        "avg_rating": round(avg_rating, 2),
        "min_rating": min_rating,
        "max_rating": max_rating,
        "rating_distribution": {str(r[0]): r[1] for r in rating_dist},
        "avg_attempts": round(avg_attempts, 2),
        "avg_response_time_ms": round(avg_response, 0),
        "total_execution_rows": total_rows,
        "top_questions": [{"question": r[0], "count": r[1]} for r in top_questions],
    }


def get_response_time_trend() -> list:
    conn = _get_connection()
    rows = conn.execute(
        """SELECT DATE(timestamp) as day,
                  AVG(response_time_ms) as avg_time,
                  COUNT(*) as query_count
           FROM queries
           WHERE response_time_ms IS NOT NULL
           GROUP BY DATE(timestamp)
           ORDER BY day"""
    ).fetchall()
    conn.close()
    return [{"day": r[0], "avg_time_ms": round(r[1], 0), "count": r[2]} for r in rows]


def get_daily_query_volume() -> list:
    conn = _get_connection()
    rows = conn.execute(
        """SELECT DATE(timestamp) as day,
                  COUNT(*) as total,
                  SUM(is_valid) as valid,
                  COUNT(*) - SUM(is_valid) as invalid
           FROM queries
           GROUP BY DATE(timestamp)
           ORDER BY day"""
    ).fetchall()
    conn.close()
    return [{"day": r[0], "total": r[1], "valid": r[2], "invalid": r[3]} for r in rows]


def get_success_rate_trend() -> list:
    conn = _get_connection()
    rows = conn.execute(
        """SELECT DATE(timestamp) as day,
                  ROUND(AVG(is_valid) * 100, 1) as success_pct
           FROM queries
           GROUP BY DATE(timestamp)
           ORDER BY day"""
    ).fetchall()
    conn.close()
    return [{"day": r[0], "success_rate": r[1]} for r in rows]


def get_avg_rating_trend() -> list:
    conn = _get_connection()
    rows = conn.execute(
        """SELECT DATE(r.timestamp) as day,
                  ROUND(AVG(r.rating), 2) as avg_rating,
                  COUNT(*) as rating_count
           FROM ratings r
           GROUP BY DATE(r.timestamp)
           ORDER BY day"""
    ).fetchall()
    conn.close()
    return [{"day": r[0], "avg_rating": r[1], "count": r[2]} for r in rows]


def get_recent_queries(limit: int = 50) -> list:
    conn = _get_connection()
    rows = conn.execute(
        """SELECT q.id, q.timestamp, q.question, q.is_valid, q.attempts,
                  q.execution_rows, q.response_time_ms, q.analysis_summary,
                  r.rating, r.feedback
           FROM queries q
           LEFT JOIN ratings r ON r.query_id = q.id
           ORDER BY q.timestamp DESC
           LIMIT ?""",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]
