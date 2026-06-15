from typing import List, TypedDict, Annotated, Optional
import operator
from langchain_core.messages import BaseMessage

class QueryAgentState(TypedDict):
    messages: Annotated[List[BaseMessage], operator.add]
    user_question: str
    attempts: int
    db_schema: str
    prompt: str
    sql_query: str
    execution_result: list          # ← was str, now list (cohérent avec ce que retourne execute_query)
    is_query_valid: bool
    error_message: Optional[str]    # ← NOUVEAU : stocke le dernier message d'erreur SQL
    # Agents 0, 2, 3
    orchestrator_plan: Optional[dict]
    analysis_result: Optional[dict]
    strategy_result: Optional[dict]