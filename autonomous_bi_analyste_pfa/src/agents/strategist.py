import json
from config.llm_config import model
from langchain_core.prompts import ChatPromptTemplate

STRATEGIST_PROMPT = """Tu es un consultant en stratégie e-commerce spécialisé sur le marché brésilien.

Question initiale : {question}
Analyse BI : {analysis}

Génère 2 à 3 recommandations concrètes. Réponds UNIQUEMENT en JSON :
{{
  "recommendations": [
    {{
      "title": "titre court",
      "detail": "explication concrète avec chiffres si possible",
      "priority": "haute ou moyenne ou faible"
    }}
  ]
}}"""

def strategize(question: str, analysis: dict) -> dict:
    prompt = ChatPromptTemplate.from_template(STRATEGIST_PROMPT)
    chain = prompt | model
    response = chain.invoke({
        "question": question,
        "analysis": json.dumps(analysis, ensure_ascii=False)
    })
    try:
        return json.loads(response.content)
    except:
        return {"recommendations": [{"title": "Voir analyse", "detail": response.content, "priority": "moyenne"}]}