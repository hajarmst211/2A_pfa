import re
import time
import os
from typing import Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta


SENSITIVE_KEYWORDS = [
    "drop table", "drop database", "delete from", "truncate",
    "insert into", "update set", "alter table", "create table",
    "destroy", "exec(", "xp_cmdshell", "shutdown",
    "pragma", "attach database", "detach database",
    "reindex", "vacuum",
]

MAX_QUESTION_LENGTH = 1000
MIN_QUESTION_LENGTH = 2
RATE_LIMIT_WINDOW_SECONDS = 60
RATE_LIMIT_MAX_REQUESTS = 20


@dataclass
class RateLimiter:
    window_seconds: int = RATE_LIMIT_WINDOW_SECONDS
    max_requests: int = RATE_LIMIT_MAX_REQUESTS
    requests: dict = field(default_factory=dict)

    def is_allowed(self, client_ip: str) -> bool:
        now = time.time()
        window_start = now - self.window_seconds

        if client_ip not in self.requests:
            self.requests[client_ip] = []

        self.requests[client_ip] = [
            t for t in self.requests[client_ip] if t > window_start
        ]

        if len(self.requests[client_ip]) >= self.max_requests:
            return False

        self.requests[client_ip].append(now)
        return True


def sanitize_question(question: str) -> str:
    if not question or not isinstance(question, str):
        return ""

    cleaned = question.strip()

    if len(cleaned) > MAX_QUESTION_LENGTH:
        cleaned = cleaned[:MAX_QUESTION_LENGTH]

    if len(cleaned) < MIN_QUESTION_LENGTH:
        return ""

    return cleaned


def contains_sql_injection_attempt(text: str) -> bool:
    text_lower = text.lower()
    for keyword in SENSITIVE_KEYWORDS:
        if keyword in text_lower:
            return True
    return False


def validate_api_key(api_key: Optional[str]) -> bool:
    if not api_key:
        return False
    if len(api_key) < 10:
        return False
    if not re.match(r'^[A-Za-z0-9_-]+$', api_key):
        return False
    return True


async def get_client_ip(request=None) -> str:
    if request is not None:
        try:
            forwarded = request.headers.get("X-Forwarded-For")
            if forwarded:
                return forwarded.split(",")[0].strip()
            real_ip = request.headers.get("X-Real-IP")
            if real_ip:
                return real_ip.strip()
            if request.client:
                return request.client.host
        except Exception:
            pass
    return "127.0.0.1"


def sanitize_error_message(error: str) -> str:
    """Sanitize SQL error messages to prevent schema/implementation leakage."""
    if not error or not isinstance(error, str):
        return error

    error_lower = error.lower()
    sensitive_patterns = [
        "sqlite_master", "sqlite_temp_master", "pragma_table_info",
        "pragma_index_list", "pragma_foreign_key_list",
    ]
    for pattern in sensitive_patterns:
        if pattern in error_lower:
            return "An internal database error occurred."

    if len(error) > 200:
        return error[:200] + "..."

    return error


def is_safe_select_query(sql: str) -> bool:
    """Ensure the generated SQL is a read-only SELECT query (no writes, DDL, DML)."""
    if not sql or not isinstance(sql, str):
        return False

    sql_clean = sql.strip().lower()
    if not (sql_clean.startswith("select") or sql_clean.startswith("with")):
        return False

    dangerous = [
        "insert ", "update ", "delete ", "drop ", "truncate ",
        "alter ", "create ", "replace ", "attach ", "detach ",
        "pragma ", "vacuum ", "reindex ",
    ]
    for keyword in dangerous:
        if keyword in sql_clean:
            return False

    return True


rate_limiter = RateLimiter()
