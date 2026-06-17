import json
from config.llm_config import model
from langchain_core.prompts import ChatPromptTemplate

ORCHESTRATOR_PROMPT = """Tu es l'orchestrateur d'un système BI multi-agents sur des données e-commerce brésilien (Olist).

Analyse la question et réponds UNIQUEMENT avec ce JSON, sans texte autour :
{{
  "needs_sql": true,
  "needs_analysis": true,
  "needs_strategy": true,
  "reformulated_question": "version clarifiée pour l'agent SQL",
  "analysis_focus": "ce que l'analyste doit mettre en avant"
}}

Question : {question}"""

def orchestrate(question: str) -> dict:
    prompt = ChatPromptTemplate.from_template(ORCHESTRATOR_PROMPT)
    chain = prompt | model
    response = chain.invoke({"question": question})
    try:
        return json.loads(response.content)
    except:
        return {
            "needs_sql": True,
            "needs_analysis": True,
            "needs_strategy": True,
            "reformulated_question": question,
            "analysis_focus": "tendances générales"
        }