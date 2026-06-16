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
from config.security import sanitize_question, contains_sql_injection_attempt, is_safe_select_query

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


class ExecuteSqlBody(BaseModel):
    sql: str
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


@app.post("/api/execute-sql")
async def execute_custom_sql(body: ExecuteSqlBody):
    sanitized_question = sanitize_question(body.question)
    if not sanitized_question:
        return JSONResponse(content={"error": "Invalid question."}, status_code=400)
    if contains_sql_injection_attempt(sanitized_question):
        return JSONResponse(
            content={"error": "Question blocked for security."}, status_code=400
        )

    sql = body.sql.strip()
    if not sql:
        return JSONResponse(content={"error": "Empty SQL query."}, status_code=400)

    if not is_safe_select_query(sql):
        return JSONResponse(
            content={"error": "Only SELECT queries are allowed."}, status_code=400
        )

    from database.connection import execute_query, check_with_explain

    explain_error = check_with_explain(sql)
    if explain_error is not None:
        return JSONResponse(
            content={"error": f"SQL validation failed: {explain_error}"}, status_code=400
        )

    result = execute_query(sql)
    if result.get("error"):
        return JSONResponse(
            content={"error": f"Execution error: {result['error']}"}, status_code=400
        )

    data = result.get("data", [])
    if not isinstance(data, list):
        data = []

    from graph.state import QueryAgentState
    from nodes.analysis_nodes import analyze_node, strategize_node
    from agents.orchestrator import orchestrate

    state: QueryAgentState = {
        "user_question": sanitized_question,
        "messages": [],
        "attempts": 0,
        "is_query_valid": True,
        "error_message": None,
        "db_schema": "",
        "sql_query": sql,
        "prompt": "",
        "execution_result": data,
        "orchestrator_plan": None,
        "analysis_result": None,
        "strategy_result": None,
    }

    plan = orchestrate(sanitized_question)
    state["orchestrator_plan"] = plan
    state["user_question"] = plan.get("reformulated_question", sanitized_question)

    analysis_result = analyze_node(state)
    state["analysis_result"] = analysis_result.get("analysis_result")

    strategy_result = strategize_node(state)
    state["strategy_result"] = strategy_result.get("strategy_result")

    start = time.time()
    elapsed = int((time.time() - start) * 1000)

    analysis = state.get("analysis_result", {}) or {}
    query_id = log_query(
        question=sanitized_question,
        attempts=0,
        is_valid=True,
        error_message=None,
        sql_query=sql,
        execution_rows=len(data),
        analysis_summary=analysis.get("summary", ""),
        response_time_ms=elapsed,
    )

    return JSONResponse(
        content={
            "query_id": query_id,
            "sql": sql,
            "data": data,
            "analysis": analysis,
            "strategy": state.get("strategy_result", {}),
            "attempts": 0,
            "valid": True,
        }
    )


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "query":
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
            elif msg_type == "execute_sql":
                question = sanitize_question(data.get("question", ""))
                sql = data.get("sql", "").strip()

                if not question:
                    await websocket.send_json(
                        {"type": "error", "message": "Invalid question."}
                    )
                    continue

                if not sql:
                    await websocket.send_json(
                        {"type": "error", "message": "Empty SQL query."}
                    )
                    continue

                if contains_sql_injection_attempt(question):
                    await websocket.send_json(
                        {"type": "error", "message": "Question blocked for security."}
                    )
                    continue

                if not is_safe_select_query(sql):
                    await websocket.send_json(
                        {"type": "error", "message": "Only SELECT queries are allowed."}
                    )
                    continue

                from database.connection import execute_query, check_with_explain

                explain_error = check_with_explain(sql)
                if explain_error is not None:
                    await websocket.send_json(
                        {"type": "error", "message": f"SQL validation failed: {explain_error}"}
                    )
                    continue

                result = execute_query(sql)
                if result.get("error"):
                    await websocket.send_json(
                        {"type": "error", "message": f"Execution error: {result['error']}"}
                    )
                    continue

                data_rows = result.get("data", [])
                if not isinstance(data_rows, list):
                    data_rows = []

                from graph.state import QueryAgentState
                from nodes.analysis_nodes import analyze_node, strategize_node
                from agents.orchestrator import orchestrate

                state: QueryAgentState = {
                    "user_question": question,
                    "messages": [],
                    "attempts": 0,
                    "is_query_valid": True,
                    "error_message": None,
                    "db_schema": "",
                    "sql_query": sql,
                    "prompt": "",
                    "execution_result": data_rows,
                    "orchestrator_plan": None,
                    "analysis_result": None,
                    "strategy_result": None,
                }

                plan = orchestrate(question)
                state["orchestrator_plan"] = plan
                state["user_question"] = plan.get("reformulated_question", question)

                analysis_result = analyze_node(state)
                state["analysis_result"] = analysis_result.get("analysis_result")

                strategy_result = strategize_node(state)
                state["strategy_result"] = strategy_result.get("strategy_result")

                analysis = state.get("analysis_result", {}) or {}
                query_id = log_query(
                    question=question,
                    attempts=0,
                    is_valid=True,
                    error_message=None,
                    sql_query=sql,
                    execution_rows=len(data_rows),
                    analysis_summary=analysis.get("summary", ""),
                    response_time_ms=0,
                )

                await websocket.send_json(
                    {
                        "type": "result",
                        "query_id": query_id,
                        "sql": sql,
                        "data": data_rows,
                        "analysis": analysis,
                        "strategy": state.get("strategy_result", {}),
                        "attempts": 0,
                        "valid": True,
                    }
                )
            else:
                await websocket.send_json(
                    {"type": "error", "message": "Expected type: query or execute_sql"}
                )

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"type": "error", "message": str(e)})
        except Exception:
            pass
