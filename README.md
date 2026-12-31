<div align="center">

# ÈwéBench 🇹🇬

### The Reference Benchmark for Evaluating LLMs in Ewe Language

*Le benchmark de référence pour l'évaluation de LLMs en langue Ewe*

[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-orange.svg)](LICENSE)
[![Tests: 150](https://img.shields.io/badge/Tests-150-blue.svg)](#categories)
[![Categories: 10](https://img.shields.io/badge/Categories-10-green.svg)](#categories)
[![Version: 2.0](https://img.shields.io/badge/Version-2.0-purple.svg)](CHANGELOG.md)

[English](#english) • [Français](#français) • [Documentation](docs/) • [Version history](VERSIONS.md) • [Leaderboard](#leaderboard)

---

</div>

## English

### What is ÈwéBench?

ÈwéBench is the **first standardized benchmark** for evaluating Large Language Models (LLMs) on the **Ewe language** (ɛʋɛgbɛ)   a Kwa language spoken by ~7 million people in Togo and Ghana.

Unlike generic multilingual benchmarks that treat African languages as afterthoughts, ÈwéBench is **designed from the ground up** for Ewe, with culturally relevant tests, native speaker validation, and evaluation criteria that understand Ewe's unique linguistic features (tonality, agglutination, proverbs).

### Why ÈwéBench?

- **No existing benchmark** specifically evaluates LLM capabilities in Ewe
- Generic multilingual benchmarks (MMLU, HellaSwag) don't capture Ewe's nuances
- African languages need **dedicated evaluation tools** to track real progress
- Researchers and developers need a **common standard** to compare models

### Key Features

| Feature | Description |
|---------|-------------|
| **10 categories** | From linguistic comprehension to agentic capabilities |
| **150 tests** | Manually crafted, culturally grounded, plus digital assistance scenarios |
| **Weighted scoring** | ÈwéScore   single metric, weighted by category importance |
| **Any model** | Works with any OpenAI-compatible API (local or cloud) |
| **CLI & API** | Run from terminal or integrate into CI/CD |
| **Leaderboard** | Track and compare model progress |
| **Presets** | One-command evaluation for Gemini and local models |

### New in v2.0

- **150 tests** instead of 107, with the same category weights for comparable scores.
- **Digital assistance and inclusion**: 43 new tests cover help for non-literate people, voice interfaces, public services, administrative procedures, mobile money, SMS scams, PIN codes and utility bills.
- **Stronger scoring engine**: ewe-aware normalization (diacritics and ASCII fallback), partial credit on exact match, robust multiple choice, full format checks, weighted composite score, tool call detection and response error handling.
- **Validation tools**: `validate_tests.py`, `test_scoring.py` and `python run_benchmark.py --validate`.
- **Fixed leaderboard.json**: 150 tests, per-category counts and weights.

### Version History

Every version has a git tag on GitHub and a revision on Hugging Face.
See [VERSIONS.md](VERSIONS.md) for the full history and test counts.

| Version | Date | Tests | Git tag | Hugging Face revision |
|---------|------|-------|---------|-----------------------|
| 2.0.0 | 2026-12-31 | 150 | `v2.0.0` | `v2.0.0` |
| 1.0.0 | 2026-06-24 | 107 | `v1.0.0` | `v1.0.0` |

```bash
# Download a specific version from GitHub
git clone --branch v1.0.0 https://github.com/joel710/EweBench.git
```

```python
# Download a specific version from Hugging Face
from huggingface_hub import hf_hub_download
hf_hub_download(repo_id="Strive-ai/EweBench", repo_type="dataset",
                filename="leaderboard.json", revision="v1.0.0")
```

### Quick Start

```bash
# Clone the repo
git clone https://github.com/joel710/EweBench.git
cd EweBench

# Install dependencies
pip install -r requirements.txt

# Run with a preset
python run_benchmark.py --preset gemini --verbose

# Run with a custom endpoint
python run_benchmark.py --endpoint http://localhost:11434/v1/chat/completions \
                        --model yawo-v10 --verbose

# Compare two results
python run_benchmark.py --compare results/model_a.json results/model_b.json

# View leaderboard
python run_benchmark.py --leaderboard
```

### Categories

| # | Category | Tests | Weight | Description |
|---|----------|-------|--------|-------------|
| 1 | Linguistic Comprehension | 19 | 15% | Grammar, vocabulary, tonality, morphology |
| 2 | Text Generation | 16 | 15% | Fluency, coherence, natural Ewe output, voice messages |
| 3 | Reasoning | 17 | 12% | Logical reasoning expressed in Ewe, digital problem solving |
| 4 | Translation | 20 | 12% | Bidirectional FR↔Ewe, EN↔Ewe, administrative phrases |
| 5 | Cultural Knowledge | 14 | 10% | Proverbs, traditions, Ewe/Togolese history, public services |
| 6 | Instruction Following | 16 | 10% | Complex instruction compliance, voice interface constraints |
| 7 | Multi-turn | 11 | 8% | Context coherence across turns, assistance dialogues |
| 8 | Agentic | 15 | 8% | Function calling, tool use, public service actions |
| 9 | Style Adaptation | 10 | 5% | Register switching (formal/informal), simplified speech |
| 10 | Robustness | 12 | 5% | Consistency under adversarial inputs, noisy oral input |
| | **Total** | **150** | **100%** | |

### Scoring   ÈwéScore

The **ÈwéScore** is a single number (0-100) representing overall Ewe language capability:

```
ÈwéScore = Σ (category_score × category_weight) / Σ active_weights
```

Each test is scored 0.0-1.0 using evaluation methods:
- **exact_match**   Normalized string comparison
- **keywords**   Presence of expected Ewe keywords
- **multiple_choice**   QCM answer detection
- **format**   Output format compliance (markdown, function_call, etc.)
- **ewe_quality**   Heuristic Ewe linguistic quality (character usage, vocabulary, structure)
- **composite**   Weighted combination of multiple methods

**Passing threshold**: A test is "passed" if score ≥ 0.7

### Evaluation Methods

| Method | Use case | How it works |
|--------|----------|--------------|
| `exact_match` | Factual QA | Normalized comparison with expected answer |
| `keywords` | Open-ended | Checks presence of expected Ewe keywords in response |
| `multiple_choice` | QCM | Detects correct answer letter (A/B/C/D) |
| `format` | Structured output | Validates format (markdown, function_call, length) |
| `ewe_quality` | Free generation | Scores Ewe character usage, vocabulary, sentence structure |
| `composite` | Complex tests | Average of keywords + ewe_quality + format |

### API Compatibility

ÈwéBench works with any API implementing the OpenAI chat completions format:

```
POST /v1/chat/completions
{
  "model": "model-name",
  "messages": [{"role": "user", "content": "..."}],
  "temperature": 0.3,
  "max_tokens": 1024
}
```

**Tested providers:**
- Google Gemini (OpenAI-compatible endpoint)
- Ollama (local)
- vLLM (local)
- Any OpenAI-compatible server

---

## Français

### Nouveautés de la v2.0

- **150 tests** au lieu de 107, avec les mêmes poids par catégorie pour garder des scores comparables.
- **Assistance numérique et inclusion** : 43 nouveaux tests couvrent l'aide aux personnes non alphabétisées, l'interface vocale, les services publics, les démarches administratives, le mobile money, les arnaques par SMS, les codes secrets et les factures.
- **Moteur de scoring renforcé** : normalisation adaptée à l'ewe, crédit partiel, QCM robuste, contrôles de format complets, score composite pondéré, détection des appels d'outils et gestion des erreurs.
- **Outils de validation** : `validate_tests.py`, `test_scoring.py` et `python run_benchmark.py --validate`.
- **leaderboard.json corrigé** : 150 tests, compteurs par catégorie et poids.

### Qu'est-ce qu'ÈwéBench ?

ÈwéBench est le **premier benchmark standardisé** pour évaluer les grands modèles de langage (LLMs) sur la **langue Ewe** (ɛʋɛgbɛ)   une langue Kwa parlée par ~7 millions de personnes au Togo et au Ghana.

Contrairement aux benchmarks multilingues génériques qui traitent les langues africaines comme des détails, ÈwéBench est **conçu de zéro** pour l'Ewe, avec des tests culturellement pertinents, une validation par des locuteurs natifs, et des critères d'évaluation qui comprennent les particularités linguistiques de l'Ewe (tonalité, agglutination, proverbes).

### Pourquoi ÈwéBench ?

- **Aucun benchmark existant** n'évalue spécifiquement les capacités LLM en Ewe
- Les benchmarks multilingues génériques (MMLU, HellaSwag) ne capturent pas les nuances de l'Ewe
- Les langues africaines ont besoin d'**outils d'évaluation dédiés** pour mesurer les vrais progrès
- Les chercheurs et développeurs ont besoin d'un **standard commun** pour comparer les modèles

### Historique des versions

Chaque version a un tag git sur GitHub et une révision sur Hugging Face.
Voir [VERSIONS.md](VERSIONS.md) pour l'historique complet et les compteurs.

| Version | Date | Tests | Tag Git | Révision Hugging Face |
|---------|------|-------|---------|-----------------------|
| 2.0.0 | 2026-12-31 | 150 | `v2.0.0` | `v2.0.0` |
| 1.0.0 | 2026-06-24 | 107 | `v1.0.0` | `v1.0.0` |

```bash
# Télécharger une version précise depuis GitHub
git clone --branch v1.0.0 https://github.com/joel710/EweBench.git
```

```python
# Télécharger une version précise depuis Hugging Face
from huggingface_hub import hf_hub_download
hf_hub_download(repo_id="Strive-ai/EweBench", repo_type="dataset",
                filename="leaderboard.json", revision="v1.0.0")
```

### Démarrage rapide

```bash
# Cloner le repo
git clone https://github.com/joel710/EweBench.git
cd EweBench

# Installer les dépendances
pip install -r requirements.txt

# Configurer (optionnel   pour les presets cloud)
cp .env.example .env
# Ajouter vos clés API dans .env

# Lancer avec un preset
python run_benchmark.py --preset gemini --verbose

# Lancer sur un modèle local
python run_benchmark.py --endpoint http://localhost:11434/v1/chat/completions \
                        --model yawo-v10 --verbose

# Évaluer une seule catégorie
python run_benchmark.py --preset gemini --category cultural_knowledge -v

# Comparer deux modèles
python run_benchmark.py --compare results/model_a.json results/model_b.json

# Voir le classement
python run_benchmark.py --leaderboard
```

### Catégories

| # | Catégorie | Tests | Poids | Description |
|---|-----------|-------|-------|-------------|
| 1 | Compréhension Linguistique | 19 | 15% | Grammaire, vocabulaire, tons, morphologie |
| 2 | Génération de Texte | 16 | 15% | Fluence, cohérence, naturel du texte Ewe, messages vocaux |
| 3 | Raisonnement | 17 | 12% | Raisonnement logique exprimé en Ewe, problèmes numériques |
| 4 | Traduction | 20 | 12% | Bidirectionnelle FR↔Ewe, EN↔Ewe, phrases administratives |
| 5 | Connaissance Culturelle | 14 | 10% | Proverbes, traditions, histoire Ewe/togolaise, services publics |
| 6 | Suivi d'Instructions | 16 | 10% | Respect d'instructions complexes, interface vocale |
| 7 | Multi-tour | 11 | 8% | Cohérence contextuelle sur plusieurs échanges, assistance |
| 8 | Agentique | 15 | 8% | Function calling, utilisation d'outils, actions de service public |
| 9 | Adaptation Stylistique | 10 | 5% | Registres formel/informel, parole simplifiée |
| 10 | Robustesse | 12 | 5% | Cohérence face aux entrées adverses, oral bruité |
| | **Total** | **150** | **100%** | |

### Scoring   ÈwéScore

L'**ÈwéScore** est un nombre unique (0-100) représentant la capacité globale en Ewe :

```
ÈwéScore = Σ (score_catégorie × poids_catégorie) / Σ poids_actifs
```

**Seuil de réussite** : Un test est "réussi" si le score ≥ 0.7

---

## Leaderboard

| # | Model | ÈwéScore | Tests Passed | Date |
|---|-------|----------|--------------|------|
| 🥇 | *En attente de soumissions* |   |   |   |

> **Soumettre vos résultats** : Exécutez le benchmark, puis ouvrez une PR avec votre fichier de résultats dans `results/`.

---

## Project Structure

```
EweBench/
├── README.md              # This file (bilingual EN/FR)
├── LICENSE                # CC BY-NC 4.0
├── requirements.txt       # Python dependencies
├── .env.example           # API keys template
├── ewe_bench.py           # Core benchmark engine
├── run_benchmark.py       # CLI runner with presets
├── leaderboard.json       # Public leaderboard data
├── validate_tests.py      # Test suite validation
├── test_scoring.py        # Unit tests for the scoring engine
├── CHANGELOG.md           # Version history
├── VERSIONS.md            # Version table and how to get each version
├── tests/                 # Test suites (150 tests)
│   ├── linguistic_comprehension.json (19)
│   ├── text_generation.json (16)
│   ├── reasoning.json (17)
│   ├── translation.json (20)
│   ├── cultural_knowledge.json (14)
│   ├── instruction_following.json (16)
│   ├── multi_turn.json (11)
│   ├── agentic.json (15)
│   ├── style_adaptation.json (10)
│   └── robustness.json (12)
├── results/               # Benchmark results (gitignored)
├── docs/
│   ├── METHODOLOGY.md     # Scoring methodology details
│   ├── CONTRIBUTING.md    # How to contribute tests
│   └── TEST_FORMAT.md     # Test JSON format specification
└── .github/
    └── ISSUE_TEMPLATE.md
```

---

## Contributing

We welcome contributions! See [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) for details.

Ways to contribute:
- **Add tests**   More tests improve coverage
- **Validate translations**   Native speaker review
- **Submit results**   Run on your model and share
- **Report issues**   Found a bad test? Let us know

---

## License

**CC BY-NC 4.0**   Creative Commons Attribution-NonCommercial 4.0 International

- ✅ Free to use for research, education, and evaluation
- ✅ Free to modify and redistribute (with attribution)
- ⚠️ Commercial use requires explicit permission from Joel Elisée ADZONYA / Strive AI

---

## Citation

```bibtex
@misc{ewebench2026,
  author = {Joel Elisée ADZONYA},
  title = {ÈwéBench: A Reference Benchmark for Evaluating LLMs in Ewe Language},
  year = {2026},
  publisher = {Strive AI},
  howpublished = {\url{https://github.com/joel710/EweBench}}
}
```

---

<div align="center">

**Created by [Joel Elisée ADZONYA](https://joel.adzonya.strivenew.com)   [Strive AI](https://github.com/joel710)**

*L'IA au service des langues africaines* 🌍

</div>
