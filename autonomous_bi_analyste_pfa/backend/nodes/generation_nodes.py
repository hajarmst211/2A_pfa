import re
from graph.state import QueryAgentState
from database.connection import execute_query, check_with_explain, is_valid_sql
from langchain_core.messages import HumanMessage, AIMessage
from config.paths import prompt_path, double_check_prompt_path, db_path
from config.llm_config import model
from config.security import is_safe_select_query
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.utilities import SQLDatabase

MAX_RETRIES = 5

db = SQLDatabase.from_uri(db_path)


def strip_sql(raw: str) -> str:
    match = re.search(r"```(?:sql)?\n?(.*?)```", raw, re.DOTALL)
    raw = match.group(1) if match else raw
    return raw.strip()


def get_instructions() -> ChatPromptTemplate:
    with open(prompt_path, "r") as f:
        prompt_template = f.read()
    return ChatPromptTemplate.from_messages([
        ("system", prompt_template),
        ("human", "{question}")
    ])


def get_schema_node(state: QueryAgentState):
    schema_info = db.get_table_info()
    return {"db_schema": schema_info}


def generate_query(state: QueryAgentState) -> dict:
    question  = state.get("user_question") or state["messages"][-1].content
    schema    = state.get("db_schema", "No schema provided")
    error_msg = state.get("error_message")

    if error_msg:
        question = f"{question}\n\n[Erreur SQL précédente à corriger]: {error_msg}"

    prompt_template = get_instructions()
    chain    = prompt_template | model
    response = chain.invoke({"question": question, "schema": schema})

    return {
        "sql_query":      strip_sql(response.content),
        "is_query_valid": False,
        "error_message":  None,
        "messages":       [response]
    }


def validate_query(state: QueryAgentState) -> dict:
    sql_query = state.get("sql_query", "")
    attempts  = state.get("attempts", 0)

    if not is_valid_sql(sql_query):
        error = "SQL invalide : doit commencer par SELECT et se terminer par ';'."
        return {
            "is_query_valid": False,
            "error_message":  error,
            "attempts":       attempts + 1,
            "messages":       [AIMessage(content=f"[Validation] {error}")]
        }

    if not is_safe_select_query(sql_query):
        error = "Requête bloquée : seules les requêtes SELECT en lecture seule sont autorisées."
        return {
            "is_query_valid": False,
            "error_message":  error,
            "attempts":       attempts + 1,
            "messages":       [AIMessage(content=f"[Validation] {error}")]
        }

    explain_error = check_with_explain(sql_query)
    if explain_error is not None:
        error = f"L'analyse syntaxique a échoué."
        return {
            "is_query_valid": False,
            "error_message":  error,
            "attempts":       attempts + 1,
            "messages":       [AIMessage(content=f"[Validation] {error}")]
        }

    execution_error = execute_query(sql_query).get("error")
    if execution_error is not None:
        error = f"Erreur lors de l'exécution de la requête."
        return {
            "is_query_valid": False,
            "error_message":  error,
            "attempts":       attempts + 1,
            "messages":       [AIMessage(content=f"[Validation] {error}")]
        }

    return {
        "is_query_valid": True,
        "error_message":  None,
        "messages":       [AIMessage(content="[Validation] SQL valide ✅")]
    }


def double_check_node(state: QueryAgentState) -> dict:
    sql_query = state.get("sql_query", "")
    schema = state.get("db_schema", "")
    if not sql_query:
        return {"is_query_valid": False, "messages": [AIMessage(content="[Double Check] No SQL to check.")]}

    with open(double_check_prompt_path, "r") as f:
        prompt_template = f.read()

    prompt = ChatPromptTemplate.from_messages([
        ("system", prompt_template),
        ("human", "Original query:\n{sql}\n\nSchema:\n{schema}")
    ])

    chain = prompt | model
    response = chain.invoke({"sql": sql_query, "dialect": "SQLite", "schema": schema})

    corrected_sql = strip_sql(response.content)

    if corrected_sql.lower().strip() != sql_query.lower().strip():
        return {
            "sql_query": corrected_sql,
            "is_query_valid": False,
            "messages": [AIMessage(content=f"[Double Check] SQL was corrected:\n\n{corrected_sql}")]
        }

    return {
        "is_query_valid": True,
        "messages": [AIMessage(content="[Double Check] SQL passed semantic verification ✅")]
    }


def should_retry(state: QueryAgentState) -> str:
    if state.get("is_query_valid"):
        return "double_check"
    elif state.get("attempts", 0) >= MAX_RETRIES:
        return "execute_query"
    else:
        return "generate_query"


def double_check_router(state: QueryAgentState) -> str:
    if state.get("is_query_valid"):
        return "execute_query"
    else:
        return "generate_query"


def execute_query_node(state: QueryAgentState) -> dict:
    sql_query = state.get("sql_query", "")

    if not state.get("is_query_valid"):
        msg = f"Impossible d'exécuter : la query SQL n'est pas valide après {state.get('attempts', 0)} tentatives."
        return {
            "execution_result": [],
            "messages":         [AIMessage(content=msg)]
        }

    result = execute_query(sql_query)
    data   = result.get("data", [])
    if not isinstance(data, list):
        data = []

    return {
        "execution_result": data,
        "messages":         [AIMessage(content=f"✅ Exécution réussie — {len(data)} lignes retournées.")]
    }


def format_agent_output(messages: list):
    print("\n" + "="*50)
    print("                AGENT SESSION LOG")
    print("="*50)
    for i, msg in enumerate(messages):
        role   = "USER" if isinstance(msg, HumanMessage) else "AGENT"
        header = f"[{i+1}] {role}:"
        print(f"\n{header}")
        print("-" * len(header))
        content = msg.content.strip()
        if "SELECT" in content.upper():
            print("SQL QUERY DETECTED:")
            print(f"  {content}")
        else:
            print(content)
        if isinstance(msg, AIMessage) and msg.usage_metadata:
            tokens = msg.usage_metadata
            print(f"\n[Usage: Input {tokens.get('input_tokens')}, Output {tokens.get('output_tokens')}]")
    print("\n" + "="*50)