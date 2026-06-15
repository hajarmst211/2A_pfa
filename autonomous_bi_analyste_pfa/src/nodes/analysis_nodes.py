from graph.state import QueryAgentState
from agents.orchestrator import orchestrate
from agents.analyst import analyze
from agents.strategist import strategize

def orchestrate_node(state: QueryAgentState):
    question = state.get("user_question") or state["messages"][-1].content
    plan = orchestrate(question)
    return {
        "orchestrator_plan": plan,
        "user_question": plan.get("reformulated_question", question)
    }

def analyze_node(state: QueryAgentState):
    question = state.get("user_question", "")
    plan = state.get("orchestrator_plan", {})
    focus = plan.get("analysis_focus", "tendances générales")
    results = state.get("execution_result", [])
    if not results:
        return {"analysis_result": {
            "summary": "Aucun résultat à analyser.",
            "key_insights": [], "anomalies": [],
            "recommended_chart": "bar",
            "chart_x": "", "chart_y": "", "chart_title": ""
        }}
    return {"analysis_result": analyze(question, focus, results)}

def strategize_node(state: QueryAgentState):
    question = state.get("user_question", "")
    analysis = state.get("analysis_result", {})
    return {"strategy_result": strategize(question, analysis)}