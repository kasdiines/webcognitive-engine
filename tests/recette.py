#!/usr/bin/env python3
"""
WebCognitive Engine - Étape 8 : recette de bout en bout.

Vérifie la chaîne complète sur l'API déjà démarrée :
  1. santé de la base vectorielle (/health) ;
  2. interface web (/app/) et tableau de bord (/analytics, /analytics/data) ;
  3. questions de validation (/chat) : réponse non vide, mots attendus présents
     dans la réponse, document attendu présent dans les sources.

Usage (serveur FastAPI et Ollama démarrés) :
  python tests/recette.py
  python tests/recette.py --base-url http://127.0.0.1:8000 --top-k 5

Un rapport Markdown est écrit dans reports/recette.md.
Code de sortie : 0 si tout passe, 1 sinon.
"""

import argparse
import json
import sys
import time
import unicodedata
from datetime import datetime
from pathlib import Path

import requests

QUESTIONS_FILE = Path(__file__).with_name("validation_questions.json")
REPORT_FILE = Path("reports") / "recette.md"


def normalize(text):
    """Minuscules, sans accents, espaces insécables remplacés."""
    text = str(text).replace("\u202f", " ").replace("\u00a0", " ").lower()
    return "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )


def check_endpoint(base_url, path, label, expect_json_key=None):
    url = base_url + path
    try:
        response = requests.get(url, timeout=15)
    except requests.RequestException as error:
        return False, f"injoignable ({error.__class__.__name__})"

    if response.status_code != 200:
        return False, f"HTTP {response.status_code}"

    if expect_json_key:
        try:
            data = response.json()
        except ValueError:
            return False, "réponse non JSON"
        if expect_json_key not in data:
            return False, f"champ « {expect_json_key} » absent"
        if expect_json_key == "segments" and not data["segments"]:
            return False, "base vide : lancez l'indexation (POST /index)"
        detail = f"{expect_json_key} = {data[expect_json_key] if not isinstance(data[expect_json_key], (list, dict)) else 'ok'}"
        return True, detail

    return True, "OK"


def run_question(base_url, item, top_k, timeout):
    started = time.time()
    try:
        response = requests.post(
            base_url + "/chat",
            json={"question": item["question"], "top_k": top_k},
            timeout=timeout,
        )
    except requests.RequestException as error:
        return {"ok": False, "problems": [f"erreur réseau : {error.__class__.__name__}"],
                "seconds": time.time() - started, "answer": "", "sources": []}

    seconds = time.time() - started
    if response.status_code != 200:
        return {"ok": False, "problems": [f"HTTP {response.status_code}"],
                "seconds": seconds, "answer": "", "sources": []}

    data = response.json()
    answer = data.get("answer") or ""
    sources = data.get("sources") or []
    problems = []

    if not answer.strip():
        problems.append("réponse vide")
    if not sources:
        problems.append("aucune source retournée")

    normalized_answer = normalize(answer)
    for keyword in item.get("expected_keywords", []):
        if normalize(keyword) not in normalized_answer:
            problems.append(f"mot attendu absent de la réponse : « {keyword} »")

    source_names = [normalize(s.get("source_file", "")) for s in sources]
    for expected in item.get("expected_sources", []):
        if not any(normalize(expected) in name for name in source_names):
            problems.append(f"document attendu absent des sources : « {expected} »")

    any_expected = item.get("expected_sources_any", [])
    if any_expected and not any(
        normalize(e) in name for e in any_expected for name in source_names
    ):
        problems.append("aucun des documents attendus dans les sources : " + ", ".join(any_expected))

    return {"ok": not problems, "problems": problems, "seconds": seconds,
            "answer": answer, "sources": sources}


def short(text, limit=220):
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + "…"


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--timeout", type=int, default=180,
                        help="délai max par question, en secondes (Ollama peut être lent)")
    parser.add_argument("--questions", default=str(QUESTIONS_FILE))
    args = parser.parse_args()

    base = args.base_url.rstrip("/")
    lines = [f"# Rapport de recette – {datetime.now():%d/%m/%Y %H:%M}", ""]
    failures = 0

    print("== 1. Infrastructure et interface ==")
    lines += ["## 1. Infrastructure et interface", "",
              "| Contrôle | Résultat | Détail |", "|---|---|---|"]
    checks = [
        ("API et base vectorielle", "/health", "segments"),
        ("Interface de chat", "/app/", None),
        ("Tableau de bord (page)", "/analytics", None),
        ("Tableau de bord (données)", "/analytics/data", "docs"),
    ]
    for label, path, key in checks:
        ok, detail = check_endpoint(base, path, label, key)
        failures += 0 if ok else 1
        print(f"  [{'OK' if ok else 'ÉCHEC'}] {label:<30} {detail}")
        lines.append(f"| {label} | {'✅' if ok else '❌'} | {detail} |")

    questions = json.loads(Path(args.questions).read_text(encoding="utf-8"))
    active = [q for q in questions if not q.get("skip")]
    skipped = len(questions) - len(active)

    print(f"\n== 2. Questions de validation ({len(active)} à exécuter, {skipped} ignorée(s)) ==")
    lines += ["", "## 2. Questions de validation", "",
              "| # | Question | Résultat | Temps | Problèmes |", "|---|---|---|---|---|"]
    details = []
    passed = 0
    times = []

    for index, item in enumerate(active, start=1):
        result = run_question(base, item, args.top_k, args.timeout)
        passed += result["ok"]
        failures += 0 if result["ok"] else 1
        times.append(result["seconds"])
        print(f"  [{'OK' if result['ok'] else 'ÉCHEC'}] Q{index} ({result['seconds']:.1f} s) {short(item['question'], 70)}")
        for problem in result["problems"]:
            print(f"        - {problem}")

        problems = "<br>".join(result["problems"]) or "—"
        lines.append(f"| {index} | {short(item['question'], 90)} | {'✅' if result['ok'] else '❌'} "
                     f"| {result['seconds']:.1f} s | {problems} |")

        details.append(f"### Q{index} – {item['question']}\n")
        if item.get("note"):
            details.append(f"*Attendu : {item['note']}*\n")
        details.append(f"**Réponse obtenue :** {short(result['answer'], 600) or '(vide)'}\n")
        if result["sources"]:
            details.append("**Sources retournées :**\n")
            for n, source in enumerate(result["sources"], start=1):
                details.append(f"{n}. `{source.get('source_file', '?')}`")
            details.append("")

    total = len(active)
    rate = (passed / total * 100) if total else 0
    average = sum(times) / len(times) if times else 0
    lines += ["", f"**Bilan : {passed}/{total} questions validées ({rate:.0f} %), "
                  f"temps moyen {average:.1f} s.**", "", "## Détail des réponses", ""] + details

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")

    print(f"\nBilan : {passed}/{total} questions validées, temps moyen {average:.1f} s.")
    print(f"Rapport écrit dans {REPORT_FILE}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
