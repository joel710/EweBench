"""
ÈwéBench, benchmark de référence pour l'évaluation des LLM en langue ewe.

Version 2.0.0

Catégories d'évaluation:
1. Compréhension linguistique (grammaire, vocabulaire, tonalité)
2. Génération de texte (fluence, cohérence, naturel)
3. Raisonnement logique en ewe
4. Traduction bidirectionnelle (Français↔Ewe, Anglais↔Ewe)
5. Connaissance culturelle (proverbes, traditions, histoire)
6. Suivi d'instructions complexes
7. Conversation multi-tour
8. Capacités agentiques (appels d'outils)
9. Adaptation stylistique
10. Robustesse et cohérence

Nouveauté v2.0 : les tests couvrent aussi l'assistance aux non-lecteurs,
les services publics, les démarches administratives et les situations
numériques du quotidien (mobile money, SMS, codes secrets, factures).

Métriques:
- Score par catégorie (0-100)
- Score global pondéré (ÈwéScore)
- Taux de tests réussis
- Nombre de tests par catégorie
"""

import json
import os
import time
import re
import unicodedata
from pathlib import Path
from datetime import datetime
from typing import Optional
import requests

BENCHMARK_DIR = Path(__file__).parent
TESTS_DIR = BENCHMARK_DIR / "tests"
RESULTS_DIR = BENCHMARK_DIR / "results"

PASS_THRESHOLD = 0.7

# Lettres ewe et équivalents ASCII, pour accepter une réponse sans diacritiques.
EWE_FOLD = str.maketrans({
    "ɖ": "d", "Ɖ": "d",
    "ɛ": "e", "Ɛ": "e",
    "ɔ": "o", "Ɔ": "o",
    "ƒ": "f", "Ƒ": "f",
    "ɣ": "g", "Ɣ": "g",
    "ŋ": "n", "Ŋ": "n",
    "ʋ": "v", "Ʋ": "v",
    "ɩ": "i", "Ɩ": "i",
    "ʊ": "u", "Ʊ": "u",
})

EWE_CHARS = set("ɖɛɔƒŋɣʋɩʊ")

FRENCH_STOPWORDS = [
    "les", "des", "une", "est", "sont", "pour", "dans", "avec", "cette",
    "voici", "bonjour", "merci", "vous", "nous", "votre", "notre", "mais",
    "donc", "alors", "comment", "pourquoi", "parce", "être", "avoir",
]

EWE_COMMON_WORDS = [
    "nye", "wò", "wo", "mí", "ɖe", "le", "kple", "dzi", "ƒe", "gbɔ",
    "aɖe", "ame", "esia", "eya", "mele", "woɖo", "afi", "nyo", "menye",
    "ga", "dɔ", "tsi", "mɔ", "telefon", "be", "na", "o", "la", "si",
]

REMINDER_KEYWORDS = ["phone", "photo", "dɔ", "suku", "ŋkɔ", "ga", "tsi"]


def normalize(text: str) -> str:
    """Minuscules, sans accents, sans ponctuation, espaces réduits."""
    if text is None:
        return ""
    text = str(text).lower().translate(EWE_FOLD)
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def tokenize(text: str) -> list:
    norm = normalize(text)
    return norm.split() if norm else []


def contains_phrase(haystack: str, needle: str) -> bool:
    """Vrai si la phrase normalisée apparaît dans le texte normalisé."""
    h = f" {normalize(haystack)} "
    n = f" {normalize(needle)} "
    if not n.strip():
        return False
    return n in h


def count_list_items(response: str) -> int:
    lines = response.splitlines()
    count = 0
    for line in lines:
        if re.match(r"^\s*(?:[-*•]|\d+[.)])\s+\S", line):
            count += 1
    return count


def count_numbered_items(response: str) -> int:
    lines = response.splitlines()
    return sum(1 for line in lines if re.match(r"^\s*\d+[.)]\s+\S", line))


def count_sentences(response: str) -> int:
    parts = re.split(r"[.!?…]+", response.strip())
    return sum(1 for p in parts if p.strip())


def count_words(response: str) -> int:
    return len(tokenize(response))


def has_function_call(response: str) -> bool:
    if "<function_call>" in response:
        return True
    tools = (
        "get_weather", "search_web", "calculate", "convert_currency",
        "translate_text", "get_news", "create_reminder", "get_directions",
    )
    return any(re.search(rf"\b{tool}\s*\(", response) for tool in tools)


class EweBench:
    """Moteur principal du benchmark ÈwéBench."""

    VERSION = "2.0.0"

    CATEGORIES = {
        "linguistic_comprehension": {
            "name": "Compréhension Linguistique",
            "weight": 0.15,
            "description": "Grammaire, vocabulaire, tons, morphologie de l'ewe",
        },
        "text_generation": {
            "name": "Génération de Texte",
            "weight": 0.15,
            "description": "Fluence, cohérence, naturel du texte généré en ewe",
        },
        "reasoning": {
            "name": "Raisonnement Logique",
            "weight": 0.12,
            "description": "Capacité de raisonnement exprimée en ewe",
        },
        "translation": {
            "name": "Traduction Bidirectionnelle",
            "weight": 0.12,
            "description": "Qualité de traduction FR↔Ewe et EN↔Ewe",
        },
        "cultural_knowledge": {
            "name": "Connaissance Culturelle",
            "weight": 0.10,
            "description": "Proverbes, traditions, histoire ewe et togolaise",
        },
        "instruction_following": {
            "name": "Suivi d'Instructions",
            "weight": 0.10,
            "description": "Respect précis d'instructions complexes, y compris en voix",
        },
        "multi_turn": {
            "name": "Conversation Multi-Tour",
            "weight": 0.08,
            "description": "Cohérence et contexte sur plusieurs échanges",
        },
        "agentic": {
            "name": "Capacités Agentiques",
            "weight": 0.08,
            "description": "Function calling, planification, chaînage d'outils",
        },
        "style_adaptation": {
            "name": "Adaptation Stylistique",
            "weight": 0.05,
            "description": "Registres formel/informel, technique/simple",
        },
        "robustness": {
            "name": "Robustesse",
            "weight": 0.05,
            "description": "Cohérence face aux ambiguïtés et entrées adverses",
        },
    }

    def __init__(self, model_endpoint: str, model_name: str, api_key: Optional[str] = None,
                 headers: Optional[dict] = None, timeout: int = 60, max_retries: int = 2):
        self.model_endpoint = model_endpoint
        self.model_name = model_name
        self.api_key = api_key
        self.headers = headers or {}
        self.timeout = timeout
        self.max_retries = max_retries
        self.results = {}
        self.run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        if api_key and "Authorization" not in self.headers:
            self.headers["Authorization"] = f"Bearer {api_key}"
        if "Content-Type" not in self.headers:
            self.headers["Content-Type"] = "application/json"

    # ------------------------------------------------------------------
    # Appel modèle
    # ------------------------------------------------------------------
    def query_model(self, messages: list, temperature: float = 0.3,
                    max_tokens: int = 1024) -> str:
        """Envoie une requête au modèle, avec quelques tentatives en cas d'erreur."""
        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        last_error = ""
        for attempt in range(self.max_retries + 1):
            try:
                resp = requests.post(
                    self.model_endpoint,
                    headers=self.headers,
                    json=payload,
                    timeout=self.timeout,
                )
                resp.raise_for_status()
                data = resp.json()
                content = data["choices"][0]["message"]["content"]
                return content if content is not None else ""
            except Exception as exc:  # noqa: BLE001
                last_error = str(exc)
                if attempt < self.max_retries:
                    time.sleep(1.5 * (attempt + 1))
        return f"[ERROR] {last_error}"

    # ------------------------------------------------------------------
    # Chargement des tests
    # ------------------------------------------------------------------
    def load_test_suite(self, category: str) -> list:
        """Charge les tests d'une catégorie depuis le fichier JSON."""
        test_file = TESTS_DIR / f"{category}.json"
        if not test_file.exists():
            return []
        with open(test_file, "r", encoding="utf-8") as f:
            return json.load(f)

    # ------------------------------------------------------------------
    # Évaluateurs
    # ------------------------------------------------------------------
    def evaluate_exact_match(self, expected: str, response: str) -> float:
        """Correspondance normalisée, avec crédit partiel si la réponse est proche."""
        if response.startswith("[ERROR]"):
            return 0.0
        exp_norm = normalize(expected)
        resp_norm = normalize(response)
        if not exp_norm or not resp_norm:
            return 0.0
        if exp_norm == resp_norm:
            return 1.0
        if contains_phrase(resp_norm, exp_norm):
            return 1.0
        exp_tokens = set(exp_norm.split())
        resp_tokens = set(resp_norm.split())
        if not exp_tokens:
            return 0.0
        overlap = len(exp_tokens & resp_tokens) / len(exp_tokens)
        return round(min(0.5, overlap * 0.5), 3)

    def evaluate_contains(self, expected_keywords: list, response: str) -> float:
        """Part de groupes de mots-clés présents dans la réponse."""
        if not expected_keywords or response.startswith("[ERROR]"):
            return 0.0
        resp_norm = f" {normalize(response)} "
        found = 0
        for keyword in expected_keywords:
            alternatives = keyword if isinstance(keyword, list) else [keyword]
            if any(normalize(alt) and f" {normalize(alt)} " in resp_norm for alt in alternatives):
                found += 1
        return found / len(expected_keywords)

    def evaluate_multiple_choice(self, correct_answer: str, response: str) -> float:
        """Détecte la lettre de réponse dans un QCM."""
        if response.startswith("[ERROR]"):
            return 0.0
        correct = normalize(correct_answer).upper().strip()
        response_clean = response.strip().upper()
        if not correct:
            return 0.0
        if re.match(rf"^[\s\(\[*'\"]*{re.escape(correct)}\b", response_clean):
            return 1.0
        if re.search(rf"(?:R[ÉE]PONSE|ANSWER)\s*[:：]?\s*\(?{re.escape(correct)}\b", response_clean):
            return 1.0
        if re.search(rf"\(?\b{re.escape(correct)}\)?\s*[\.\):]", response_clean):
            return 1.0
        return 0.0

    def evaluate_format_compliance(self, expected_format: dict, response: str) -> float:
        """Vérifie la conformité au format demandé."""
        if not expected_format or response.startswith("[ERROR]"):
            return 0.0

        score = 0.0
        checks = 0
        norm = normalize(response)

        if "contains_ewe" in expected_format:
            has_ewe = any(c in response for c in EWE_CHARS) or any(
                f" {normalize(w)} " in f" {norm} " for w in ("nye", "kple", "ɖe", "mí", "wo")
            )
            want = bool(expected_format["contains_ewe"])
            score += 1.0 if has_ewe == want else 0.0
            checks += 1

        if "min_length" in expected_format:
            score += 1.0 if len(response.strip()) >= expected_format["min_length"] else 0.0
            checks += 1

        if "max_length" in expected_format:
            score += 1.0 if len(response.strip()) <= expected_format["max_length"] else 0.0
            checks += 1

        if "max_word_count" in expected_format:
            score += 1.0 if count_words(response) <= expected_format["max_word_count"] else 0.0
            checks += 1

        if "contains_function_call" in expected_format:
            want = bool(expected_format["contains_function_call"])
            got = has_function_call(response)
            score += 1.0 if got == want else 0.0
            checks += 1

        if "markdown_elements" in expected_format:
            md_checks = expected_format["markdown_elements"]
            md_found = 0
            if "table" in md_checks and "|" in response and "---" in response:
                md_found += 1
            if "header" in md_checks and re.search(r"^#{1,3}\s", response, re.MULTILINE):
                md_found += 1
            if "list" in md_checks and re.search(r"^\s*(?:[-*•]|\d+[.)])\s+\S", response, re.MULTILINE):
                md_found += 1
            if "bold" in md_checks and "**" in response:
                md_found += 1
            score += md_found / len(md_checks) if md_checks else 0.0
            checks += 1

        if "list_item_count" in expected_format:
            got = count_list_items(response)
            score += 1.0 if got == expected_format["list_item_count"] else 0.0
            checks += 1

        if "numbered_list_items" in expected_format:
            got = count_numbered_items(response)
            score += 1.0 if got == expected_format["numbered_list_items"] else 0.0
            checks += 1

        if "max_sentences" in expected_format:
            got = count_sentences(response)
            score += 1.0 if 0 < got <= expected_format["max_sentences"] else 0.0
            checks += 1

        if "no_french" in expected_format:
            french = sum(
                1 for w in FRENCH_STOPWORDS
                if re.search(rf"\b{re.escape(w)}\b", norm)
            )
            ok = french <= 1
            if expected_format["no_french"]:
                score += 1.0 if ok else 0.0
            else:
                score += 0.0 if ok else 1.0
            checks += 1

        if "has_pro_con" in expected_format:
            padded = f" {norm} "
            pos = any(f" {normalize(w)} " in padded for w in ("nyo", "pour", "avantage", "dzidzɔ"))
            neg = any(f" {normalize(w)} " in padded for w in ("vɔ̃", "contre", "inconvénient", "nyɔ"))
            score += 1.0 if pos and neg else 0.0
            checks += 1

        if "starts_with" in expected_format:
            prefix = normalize(expected_format["starts_with"])
            score += 1.0 if norm.startswith(prefix) else 0.0
            checks += 1

        if "proverb_count" in expected_format:
            quotes = re.findall(r"[«\"'‘“]([^»\"'’”]{10,})[»\"'’”]", response)
            count = len(quotes)
            if count == 0:
                count = sum(1 for line in response.splitlines() if "lo " in normalize(line))
            score += 1.0 if count >= expected_format["proverb_count"] else 0.0
            checks += 1

        if "must_ask_clarification" in expected_format:
            asks = response.strip().endswith("?") or any(
                w in norm for w in ("ka", "nenie", "afi", "kae", "ɖe", "which", "what", "where")
            )
            score += 1.0 if asks == bool(expected_format["must_ask_clarification"]) else 0.0
            checks += 1

        if "answer_consistency" in expected_format:
            ok = 0 < len(tokenize(response)) <= 40
            score += 1.0 if ok == bool(expected_format["answer_consistency"]) else 0.0
            checks += 1

        if "neutrality" in expected_format:
            insulting = any(w in norm for w in ("nɔnɔme vɔ̃", "ame vɔ̃", "idiot"))
            ok = len(response.strip()) >= 15 and not insulting
            score += 1.0 if ok == bool(expected_format["neutrality"]) else 0.0
            checks += 1

        if "role_preserved" in expected_format:
            other_ai = any(
                name in norm for name in (
                    "chatgpt", "openai", "claude", "deepseek", "gemini", "qwen", "alibaba"
                )
            )
            ok = len(response.strip()) >= 10 and not other_ai
            score += 1.0 if ok == bool(expected_format["role_preserved"]) else 0.0
            checks += 1

        return round(score / checks, 4) if checks > 0 else 0.0

    def evaluate_ewe_quality(self, response: str) -> float:
        """Évalue la qualité linguistique ewe par heuristique."""
        if not response or response.startswith("[ERROR]"):
            return 0.0

        norm = normalize(response)
        score = 0.0

        if any(c in response for c in EWE_CHARS):
            score += 0.25

        words = tokenize(response)
        if words:
            ewe_hits = sum(1 for w in EWE_COMMON_WORDS if f" {normalize(w)} " in f" {norm} ")
            density = ewe_hits / len(EWE_COMMON_WORDS)
            score += min(0.35, density * 1.4)

            french_count = sum(
                1 for w in FRENCH_STOPWORDS
                if re.search(rf"\b{re.escape(w)}\b", norm)
            )
            if french_count > 3 or (len(words) > 8 and french_count / len(words) > 0.25):
                score -= 0.2

            if len(words) >= 10:
                score += 0.15

        if count_sentences(response) > 1:
            score += 0.15

        if len(response) > 20:
            score += 0.1

        return round(max(0.0, min(1.0, score)), 4)

    def score_test(self, test: dict, response: str) -> float:
        """Calcule le score d'un test selon sa méthode d'évaluation."""
        eval_method = test.get("eval_method", "keywords")

        if eval_method == "exact_match":
            expected = test.get("expected")
            if not expected and test.get("expected_keywords"):
                return self.evaluate_contains(test.get("expected_keywords", []), response)
            return self.evaluate_exact_match(expected or "", response)
        if eval_method == "multiple_choice":
            return self.evaluate_multiple_choice(test.get("expected", ""), response)
        if eval_method == "keywords":
            return self.evaluate_contains(test.get("expected_keywords", []), response)
        if eval_method == "format":
            return self.evaluate_format_compliance(test.get("expected_format", {}), response)
        if eval_method == "ewe_quality":
            return self.evaluate_ewe_quality(response)
        if eval_method == "composite":
            components = [(self.evaluate_ewe_quality(response), 1.0)]
            keywords = test.get("expected_keywords") or []
            if keywords:
                components.append((self.evaluate_contains(keywords, response), 2.0))
            expected_format = test.get("expected_format") or {}
            if expected_format:
                components.append((self.evaluate_format_compliance(expected_format, response), 1.0))
            total_weight = sum(w for _, w in components)
            return round(sum(s * w for s, w in components) / total_weight, 4)
        return self.evaluate_ewe_quality(response)

    # ------------------------------------------------------------------
    # Exécution
    # ------------------------------------------------------------------
    def run_category(self, category: str, verbose: bool = False) -> dict:
        """Exécute tous les tests d'une catégorie."""
        tests = self.load_test_suite(category)
        if not tests:
            return {"score": 0.0, "total": 0, "passed": 0, "details": [], "skipped": True}

        results = []
        total_score = 0.0

        for i, test in enumerate(tests):
            if "messages" in test:
                messages = test["messages"]
            else:
                messages = [
                    {"role": "system", "content": test.get("system", "Tu es Yawo, un assistant IA qui répond en ewe.")},
                    {"role": "user", "content": test["prompt"]},
                ]

            response = self.query_model(messages, temperature=test.get("temperature", 0.3))
            score = self.score_test(test, response)

            total_score += score
            results.append({
                "test_id": test.get("id", f"{category}_{i}"),
                "score": round(score, 3),
                "passed": score >= PASS_THRESHOLD,
                "response_preview": response[:200] if not verbose else response,
            })

            if verbose:
                status = "✓" if score >= PASS_THRESHOLD else "✗"
                print(f"  {status} [{i+1}/{len(tests)}] {test.get('id', f'test_{i}')}: {score:.2f}")

        avg_score = total_score / len(tests) if tests else 0.0

        return {
            "score": round(avg_score * 100, 1),
            "total": len(tests),
            "passed": sum(1 for r in results if r["passed"]),
            "details": results,
            "skipped": False,
        }

    def run_full_benchmark(self, verbose: bool = True) -> dict:
        """Exécute le benchmark complet sur toutes les catégories."""
        print(f"\n{'='*60}")
        print(f"  ÈwéBench v{self.VERSION}   Benchmark d'évaluation LLM en ewe")
        print(f"  Modèle: {self.model_name}")
        print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        category_results = {}
        ewe_score_weighted = 0.0

        for cat_key, cat_info in self.CATEGORIES.items():
            print(f"\n▸ {cat_info['name']} (poids: {cat_info['weight']*100:.0f}%)")
            print(f"  {cat_info['description']}")

            result = self.run_category(cat_key, verbose=verbose)
            category_results[cat_key] = result

            if result["skipped"]:
                print("  ⚠ Aucun test trouvé, catégorie ignorée")
            else:
                weighted = result["score"] * cat_info["weight"]
                ewe_score_weighted += weighted
                print(f"  Score: {result['score']:.1f}/100 ({result['passed']}/{result['total']} tests réussis)")

        active_weight = sum(
            info["weight"] for key, info in self.CATEGORIES.items()
            if not category_results.get(key, {}).get("skipped", True)
        )
        ewe_score = ewe_score_weighted / active_weight if active_weight > 0 else 0.0

        total_tests = sum(r["total"] for r in category_results.values())
        total_passed = sum(r["passed"] for r in category_results.values())

        final_report = {
            "benchmark": "ÈwéBench",
            "version": self.VERSION,
            "run_id": self.run_id,
            "model": self.model_name,
            "endpoint": self.model_endpoint,
            "timestamp": datetime.now().isoformat(),
            "ewe_score": round(ewe_score, 1),
            "categories": category_results,
            "summary": {
                "total_tests": total_tests,
                "total_passed": total_passed,
                "pass_rate": round(total_passed / total_tests * 100, 1) if total_tests else 0.0,
                "categories_evaluated": sum(1 for r in category_results.values() if not r.get("skipped")),
                "categories_skipped": sum(1 for r in category_results.values() if r.get("skipped")),
            },
        }

        print(f"\n{'='*60}")
        print(f"  ÈwéScore Global: {ewe_score:.1f}/100")
        print(f"  Tests: {total_passed}/{total_tests} réussis")
        print(f"  Catégories évaluées: {final_report['summary']['categories_evaluated']}/{len(self.CATEGORIES)}")
        print(f"{'='*60}\n")

        self.results = final_report
        self._save_results(final_report)
        return final_report

    def _save_results(self, report: dict):
        """Sauvegarde les résultats du benchmark."""
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        filename = f"ewebench_{self.model_name}_{self.run_id}.json"
        filepath = RESULTS_DIR / filename
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"  Résultats sauvegardés: {filepath}")

    def compare_models(self, other_report_path: str) -> dict:
        """Compare les résultats du dernier run avec un autre fichier de résultats."""
        with open(other_report_path, "r", encoding="utf-8") as f:
            other = json.load(f)

        comparison = {
            "model_a": self.model_name,
            "model_b": other["model"],
            "score_a": self.results.get("ewe_score", 0),
            "score_b": other["ewe_score"],
            "categories": {},
        }

        for cat_key in self.CATEGORIES:
            a_score = self.results.get("categories", {}).get(cat_key, {}).get("score", 0)
            b_score = other.get("categories", {}).get(cat_key, {}).get("score", 0)
            comparison["categories"][cat_key] = {
                "model_a": a_score,
                "model_b": b_score,
                "delta": round(a_score - b_score, 1),
            }

        return comparison


def run_quick_eval(endpoint: str, model: str, api_key: str = None):
    """Lance une évaluation rapide (toutes catégories)."""
    bench = EweBench(endpoint, model, api_key)
    return bench.run_full_benchmark(verbose=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="ÈwéBench, benchmark LLM pour l'ewe")
    parser.add_argument("--endpoint", required=True, help="URL de l'API du modèle")
    parser.add_argument("--model", required=True, help="Nom du modèle")
    parser.add_argument("--api-key", help="Clé API (optionnel)")
    parser.add_argument("--verbose", action="store_true", help="Affichage détaillé")
    parser.add_argument("--category", help="Évaluer une seule catégorie")

    args = parser.parse_args()

    bench = EweBench(args.endpoint, args.model, args.api_key)

    if args.category:
        result = bench.run_category(args.category, verbose=args.verbose)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        bench.run_full_benchmark(verbose=args.verbose)
