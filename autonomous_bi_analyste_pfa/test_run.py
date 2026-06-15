"""
test_run.py — Test du pipeline complet sans Streamlit
Lance depuis le dossier src/ :  python test_run.py
"""

import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

from langchain_core.messages import HumanMessage
from graph.workflow import app

# ─── Questions de test (simple → complexe) ────────────────────────────────────
TEST_QUESTIONS = [
    "Combien de commandes y a-t-il au total ?",
    "Quel est le chiffre d'affaires total par état brésilien ?",
    "Quels sont les 5 vendeurs avec le meilleur score de satisfaction client ?",
]

def run_test(question: str):
    print("\n" + "="*60)
    print(f"❓ Question : {question}")
    print("="*60)

    inputs = {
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

    result = app.invoke(inputs)

    print(f"\n🔧 SQL généré ({result.get('attempts', 0)} tentative(s)) :")
    print(result.get("sql_query", "—"))

    if not result.get("is_query_valid"):
        print(f"⛔ SQL invalide. Dernière erreur : {result.get('error_message')}")
    else:
        data = result.get("execution_result", [])
        print(f"\n📋 {len(data)} ligne(s) retournée(s). Aperçu :")
        for row in data[:3]:
            print(" ", row)

    analysis = result.get("analysis_result") or {}
    print(f"\n🔍 Résumé analyste : {analysis.get('summary', '—')}")

    strategy = result.get("strategy_result") or {}
    recs = strategy.get("recommendations", [])
    if recs:
        print(f"\n💡 1ère recommandation : {recs[0].get('title')} ({recs[0].get('priority')})")

    print("\n✅ Test terminé.")


if __name__ == "__main__":
    # Lance un seul test ou tous
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true", help="Lancer tous les tests")
    parser.add_argument("--question", type=str, help="Question custom à tester")
    args = parser.parse_args()

    if args.question:
        run_test(args.question)
    elif args.all:
        for q in TEST_QUESTIONS:
            run_test(q)
    else:
        run_test(TEST_QUESTIONS[0])  # test simple par défaut