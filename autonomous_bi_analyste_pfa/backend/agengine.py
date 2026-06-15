import sys, os
sys.path.append(os.path.dirname(__file__))

from langchain_core.messages import HumanMessage, AIMessage
from nodes.analysis_nodes import orchestrate_node, analyze_node, strategize_node
from nodes.generation_nodes import (
    get_schema_node, generate_query, validate_query,
    double_check_node, execute_query_node, should_retry, double_check_router,
)

async def process_question(
    question: str,
    progress_callback=None,
) -> dict:
    state = {
        "user_question":    question,
        "messages":         [HumanMessage(content=question)],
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

    async def progress(node, status, detail=None):
        if progress_callback:
            await progress_callback(node, status, detail)

    await progress("orchestrate", "started")
    state.update(orchestrate_node(state))
    await progress("orchestrate", "completed")

    await progress("get_schema", "started")
    state.update(get_schema_node(state))
    await progress("get_schema", "completed")

    while True:
        await progress("generate_sql", "started")
        state.update(generate_query(state))
        await progress("generate_sql", "completed")

        await progress("validate_sql", "started")
        state.update(validate_query(state))
        await progress("validate_sql", "completed")

        route = should_retry(state)
        if route == "double_check":
            await progress("double_check", "started")
            state.update(double_check_node(state))
            await progress("double_check", "completed")

            if double_check_router(state) == "execute_query":
                break
        elif route == "execute_query":
            break

    await progress("execute_sql", "started")
    state.update(execute_query_node(state))
    count = len(state.get("execution_result", []))
    await progress("execute_sql", "completed", detail=f"{count} rows returned")

    await progress("analyze", "started")
    state.update(analyze_node(state))
    await progress("analyze", "completed")

    await progress("strategize", "started")
    state.update(strategize_node(state))
    await progress("strategize", "completed")

    return state
