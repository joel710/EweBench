#!/usr/bin/env python3
"""
Validation de la suite de tests ÈwéBench.

Vérifie la structure JSON, les identifiants uniques, les champs requis,
les méthodes d'évaluation et la cohérence des compteurs avec leaderboard.json.

Usage:
    python validate_tests.py
"""

import json
import sys
from pathlib import Path

from ewe_bench import EweBench, TESTS_DIR, BENCHMARK_DIR

EXPECTED_COUNTS = {
    "linguistic_comprehension": 19,
    "text_generation": 16,
    "reasoning": 17,
    "translation": 20,
    "cultural_knowledge": 14,
    "instruction_following": 16,
    "multi_turn": 11,
    "agentic": 15,
    "style_adaptation": 10,
    "robustness": 12,
}

ALLOWED_METHODS = {
    "exact_match", "keywords", "multiple_choice", "format",
    "ewe_quality", "composite",
}

ALLOWED_FORMAT_KEYS = {
    "contains_ewe", "min_length", "max_length", "max_word_count",
    "contains_function_call", "markdown_elements", "list_item_count",
    "numbered_list_items", "max_sentences", "no_french", "has_pro_con",
    "starts_with", "proverb_count", "must_ask_clarification",
    "answer_consistency", "neutrality", "role_preserved",
}


def validate() -> tuple[list[str], dict]:
    errors: list[str] = []
    counts: dict[str, int] = {}
    seen_ids: set[str] = set()

    for category, expected in EXPECTED_COUNTS.items():
        path = TESTS_DIR / f"{category}.json"
        if not path.exists():
            errors.append(f"{category}: fichier manquant")
            continue
        try:
            tests = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{category}: JSON invalide ({exc})")
            continue
        if not isinstance(tests, list):
            errors.append(f"{category}: le fichier doit contenir un tableau")
            continue

        counts[category] = len(tests)
        if len(tests) != expected:
            errors.append(f"{category}: {len(tests)} tests au lieu de {expected}")

        for test in tests:
            test_id = test.get("id")
            if not test_id:
                errors.append(f"{category}: test sans id")
                continue
            if test_id in seen_ids:
                errors.append(f"{test_id}: identifiant en double")
            seen_ids.add(test_id)

            has_prompt = bool(test.get("prompt"))
            has_messages = bool(test.get("messages"))
            if has_prompt == has_messages:
                errors.append(f"{test_id}: il faut soit prompt, soit messages")
            if has_messages:
                for message in test["messages"]:
                    if message.get("role") not in {"system", "user", "assistant"}:
                        errors.append(f"{test_id}: rôle de message invalide")
                        break
                    if not message.get("content"):
                        errors.append(f"{test_id}: message vide")
                        break

            method = test.get("eval_method")
            if method not in ALLOWED_METHODS:
                errors.append(f"{test_id}: méthode inconnue '{method}'")
                continue

            if method == "keywords" and not test.get("expected_keywords"):
                errors.append(f"{test_id}: mots-clés manquants")
            if method == "exact_match" and not test.get("expected") and not test.get("expected_keywords"):
                errors.append(f"{test_id}: réponse attendue manquante")
            if method == "multiple_choice" and not test.get("expected"):
                errors.append(f"{test_id}: réponse attendue manquante")
            if method in {"format", "composite"}:
                fmt = test.get("expected_format") or {}
                if method == "format" and not fmt:
                    errors.append(f"{test_id}: expected_format manquant")
                unknown = set(fmt) - ALLOWED_FORMAT_KEYS
                if unknown:
                    errors.append(f"{test_id}: clés de format inconnues {sorted(unknown)}")
            if method == "composite" and not test.get("expected_keywords") and not test.get("expected_format"):
                errors.append(f"{test_id}: composite sans mots-clés ni format")

            keywords = test.get("expected_keywords") or []
            if not isinstance(keywords, list):
                errors.append(f"{test_id}: expected_keywords doit être une liste")
            else:
                for keyword in keywords:
                    if not isinstance(keyword, (str, list)) or not keyword:
                        errors.append(f"{test_id}: mot-clé vide ou invalide")
            if not test.get("description"):
                errors.append(f"{test_id}: description manquante")

    weights = sum(info["weight"] for info in EweBench.CATEGORIES.values())
    if abs(weights - 1.0) > 1e-6:
        errors.append(f"poids des catégories: somme {weights:.3f}, attendu 1.000")

    total = sum(counts.values())
    expected_total = sum(EXPECTED_COUNTS.values())
    if total != expected_total:
        errors.append(f"total: {total} tests, attendu {expected_total}")

    leaderboard_path = BENCHMARK_DIR / "leaderboard.json"
    if leaderboard_path.exists():
        leaderboard = json.loads(leaderboard_path.read_text(encoding="utf-8"))
        if leaderboard.get("total_tests") != total:
            errors.append(
                f"leaderboard.json: total_tests={leaderboard.get('total_tests')}, attendu {total}"
            )
        if sorted(leaderboard.get("categories", [])) != sorted(EweBench.CATEGORIES):
            errors.append("leaderboard.json: liste des catégories différente du moteur")
        for key, value in counts.items():
            recorded = leaderboard.get("category_tests", {}).get(key)
            if recorded != value:
                errors.append(
                    f"leaderboard.json: {key}={recorded}, attendu {value}"
                )
    else:
        errors.append("leaderboard.json: fichier manquant")

    return errors, counts


def main() -> int:
    errors, counts = validate()
    print("ÈwéBench, validation de la suite de tests")
    print(f"Version du moteur: {EweBench.VERSION}")
    for category in EXPECTED_COUNTS:
        print(f"  {category:<26} {counts.get(category, 0):>3} tests")
    print(f"  {'TOTAL':<26} {sum(counts.values()):>3} tests")

    if errors:
        print(f"\n{len(errors)} erreur(s):")
        for error in errors:
            print(f"  - {error}")
        return 1
    print("\nAucune erreur. Suite valide.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
