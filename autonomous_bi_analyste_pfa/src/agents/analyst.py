# analyst.py

import json
import pandas as pd
from config.llm_config import model
from langchain_core.prompts import ChatPromptTemplate

ANALYST_PROMPT = """Tu es un analyste BI expert sur les données e-commerce Olist (Brésil).

Question : {question}
Focus : {focus}
Résultats SQL (résumé statistique) : {sql_results}

Réponds UNIQUEMENT en JSON :
{{
  "summary": "résumé en 2-3 phrases",
  "key_insights": ["insight 1", "insight 2", "insight 3"],
  "anomalies": ["point d'attention si pertinent"],
  "recommended_chart": "bar ou line ou pie ou scatter",
  "chart_x": "colonne pour axe X",
  "chart_y": "colonne pour axe Y",
  "chart_title": "titre du graphique"
}}"""


def _build_data_summary(sql_results: list) -> str:
    """
    AMÉLIORATION : au lieu d'envoyer 50 lignes brutes au LLM,
    on envoie un résumé intelligent :
    - Nombre total de lignes
    - describe() statistique (min, max, mean, std)
    - Les 5 premières lignes pour le contexte
    Cela réduit les tokens ET améliore la qualité de l'analyse.
    """
    if not sql_results or not isinstance(sql_results, list):
        return "Aucun résultat."

    try:
        df = pd.DataFrame(sql_results)
        total_rows = len(df)
        preview    = df.head(5).to_dict(orient="records")

        # Statistiques uniquement sur les colonnes numériques
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        stats = {}
        if numeric_cols:
            stats = df[numeric_cols].describe().round(2).to_dict()

        summary = {
            "total_lignes": total_rows,
            "colonnes": df.columns.tolist(),
            "apercu_5_premieres_lignes": preview,
            "statistiques": stats,
        }
        return json.dumps(summary, ensure_ascii=False, default=str)

    except Exception as e:
        # Fallback : envoyer les 30 premières lignes brutes
        return str(sql_results[:30])


def analyze(question: str, focus: str, sql_results: list) -> dict:
    data_summary = _build_data_summary(sql_results)

    prompt = ChatPromptTemplate.from_template(ANALYST_PROMPT)
    chain  = prompt | model
    response = chain.invoke({
        "question":    question,
        "focus":       focus,
        "sql_results": data_summary,
    })
    try:
        return json.loads(response.content)
    except Exception:
        return {
            "summary":           response.content,
            "key_insights":      [],
            "anomalies":         [],
            "recommended_chart": "bar",
            "chart_x":           "",
            "chart_y":           "",
            "chart_title":       "Résultats",
        }