import sys, os, json, time

sys.path.append(os.path.dirname(__file__))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional

from agengine import process_question
from evaluation.metrics import (
    init_metrics_db,
    get_metrics_summary,
    get_recent_queries,
    save_rating,
    log_query,
)
from config.security import sanitize_question, contains_sql_injection_attempt

init_metrics_db()

app = FastAPI(title="Autonomous BI Analyst API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RatingBody(BaseModel):
    query_id: int
    rating: int
    feedback: Optional[str] = None


class QueryBody(BaseModel):
    question: str


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/metrics")
async def metrics():
    return JSONResponse(content=get_metrics_summary())


@app.get("/api/queries")
async def queries(limit: int = 50):
    return JSONResponse(content=get_recent_queries(limit))


@app.post("/api/ratings")
async def ratings(body: RatingBody):
    save_rating(body.query_id, body.rating, body.feedback or "")
    return {"status": "ok"}


@app.post("/api/query")
async def query_sync(body: QueryBody):
    sanitized = sanitize_question(body.question)
    if not sanitized:
        return JSONResponse(content={"error": "Invalid question."}, status_code=400)
    if contains_sql_injection_attempt(sanitized):
        return JSONResponse(
            content={"error": "Question blocked for security."}, status_code=400
        )

    start = time.time()
    result = await process_question(sanitized)
    elapsed = int((time.time() - start) * 1000)

    analysis = result.get("analysis_result", {}) or {}
    query_id = log_query(
        question=sanitized,
        attempts=result.get("attempts", 0),
        is_valid=result.get("is_query_valid", False),
        error_message=result.get("error_message"),
        sql_query=result.get("sql_query", ""),
        execution_rows=len(result.get("execution_result", [])),
        analysis_summary=analysis.get("summary", ""),
        response_time_ms=elapsed,
    )

    return JSONResponse(
        content={
            "query_id": query_id,
            "sql": result.get("sql_query", ""),
            "data": result.get("execution_result", []),
            "analysis": analysis,
            "strategy": result.get("strategy_result", {}),
            "attempts": result.get("attempts", 0),
            "valid": result.get("is_query_valid", False),
        }
    )


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_json()
            if data.get("type") != "query":
                await websocket.send_json(
                    {"type": "error", "message": "Expected type: query"}
                )
                continue

            question = sanitize_question(data.get("question", ""))
            if not question:
                await websocket.send_json(
                    {"type": "error", "message": "Invalid question."}
                )
                continue

            if contains_sql_injection_attempt(question):
                await websocket.send_json(
                    {"type": "error", "message": "Question blocked for security."}
                )
                continue

            start = time.time()

            async def send_progress(node, status, detail=None):
                msg = {"type": "progress", "node": node, "status": status}
                if detail:
                    msg["detail"] = detail
                await websocket.send_json(msg)

            result = await process_question(question, progress_callback=send_progress)
            elapsed = int((time.time() - start) * 1000)

            analysis = result.get("analysis_result", {}) or {}
            query_id = log_query(
                question=question,
                attempts=result.get("attempts", 0),
                is_valid=result.get("is_query_valid", False),
                error_message=result.get("error_message"),
                sql_query=result.get("sql_query", ""),
                execution_rows=len(result.get("execution_result", [])),
                analysis_summary=analysis.get("summary", ""),
                response_time_ms=elapsed,
            )

            await websocket.send_json(
                {
                    "type": "result",
                    "query_id": query_id,
                    "sql": result.get("sql_query", ""),
                    "data": result.get("execution_result", []),
                    "analysis": analysis,
                    "strategy": result.get("strategy_result", {}),
                    "attempts": result.get("attempts", 0),
                    "valid": result.get("is_query_valid", False),
                }
            )

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
