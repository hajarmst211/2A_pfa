import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from graph.state import QueryAgentState
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage

from nodes.generation_nodes import (
    get_schema_node,
    generate_query,
    validate_query,
    double_check_node,
    execute_query_node,
    should_retry,
    double_check_router,
)
from nodes.analysis_nodes import orchestrate_node, analyze_node, strategize_node

workflow = StateGraph(QueryAgentState)

workflow.add_node("orchestrate",    orchestrate_node)
workflow.add_node("get_schema",     get_schema_node)
workflow.add_node("generate_query", generate_query)
workflow.add_node("validate_query", validate_query)
workflow.add_node("double_check",   double_check_node)
workflow.add_node("execute_query",  execute_query_node)
workflow.add_node("analyze",        analyze_node)
workflow.add_node("strategize",     strategize_node)

workflow.add_edge(START,            "orchestrate")
workflow.add_edge("orchestrate",    "get_schema")
workflow.add_edge("get_schema",     "generate_query")
workflow.add_edge("generate_query", "validate_query")

workflow.add_conditional_edges(
    "validate_query",
    should_retry,
    {
        "generate_query": "generate_query",
        "double_check":   "double_check",
        "execute_query":  "execute_query",
    }
)

workflow.add_conditional_edges(
    "double_check",
    double_check_router,
    {
        "generate_query": "generate_query",
        "execute_query":  "execute_query",
    }
)

workflow.add_edge("execute_query",  "analyze")
workflow.add_edge("analyze",        "strategize")
workflow.add_edge("strategize",     END)

app = workflow.compile()