# ÈwéBench   Version history

[English](#english) • [Français](#français)

Every published version has a git tag on GitHub and a git tag (revision) on
Hugging Face. The test counts below are verified by `validate_tests.py`.

---

## English

### Versions

| Version | Date | Tests | Categories | Scoring engine | GitHub tag | Hugging Face revision |
|---------|------|-------|------------|----------------|------------|-----------------------|
| **2.0.0** | 2026-12-31 | 150 | 10 | v2.0 (weighted composite, ewe normalization, full format checks) | `v2.0.0` | `v2.0.0` |
| **1.0.0** | 2026-06-24 | 107 | 10 | v1.0 (weighted average, basic methods) | `v1.0.0` | `v1.0.0` |

### Tests per category

| Category | Weight | v1.0.0 | v2.0.0 |
|----------|--------|--------|--------|
| Linguistic Comprehension | 15% | 15 | 19 |
| Text Generation | 15% | 12 | 16 |
| Reasoning | 12% | 12 | 17 |
| Translation | 12% | 12 | 20 |
| Cultural Knowledge | 10% | 10 | 14 |
| Instruction Following | 10% | 10 | 16 |
| Multi-turn | 8% | 8 | 11 |
| Agentic | 8% | 10 | 15 |
| Style Adaptation | 5% | 8 | 10 |
| Robustness | 5% | 10 | 12 |
| **Total** | **100%** | **107** | **150** |

The category weights are the same in both versions, so an ÈwéScore from
v1.0.0 and a score from v2.0.0 use the same scale. However, the tests are not
identical: 43 tests were added in v2.0.0. Scores from v1.0.0 are kept in the
leaderboard as historical results and are marked as v1.0.

### What changed in 2.0.0

- 43 new tests focused on assistance and digital inclusion: help for
  non-literate people, voice interfaces, public services, administrative
  procedures, mobile money, SMS scams, PIN codes and utility bills.
- Scoring engine v2.0: tolerant Ewe normalization, partial credit on exact
  match, robust multiple choice, complete format checks, weighted composite
  score, tool call detection, error handling, every category is run.
- New tools: `validate_tests.py`, `test_scoring.py`, `run_benchmark.py --validate`.
- `leaderboard.json` fixed: 150 tests, version 2.0.0, per-category counts and weights.

### Get a specific version

GitHub:

```bash
git clone --branch v1.0.0 https://github.com/joel710/EweBench.git
git clone --branch v2.0.0 https://github.com/joel710/EweBench.git
```

Hugging Face:

```python
from huggingface_hub import hf_hub_download

path = hf_hub_download(
    repo_id="Strive-ai/EweBench",
    repo_type="dataset",
    filename="leaderboard.json",
    revision="v1.0.0",  # or "v2.0.0"
)
```

```bash
git clone https://huggingface.co/datasets/Strive-ai/EweBench
cd EweBench
git checkout v1.0.0
```

Tags on both platforms point to the exact commit of each version, so the
history can be checked with `git log` and the file list of each tag.

---

## Français

### Versions

| Version | Date | Tests | Catégories | Moteur de scoring | Tag GitHub | Révision Hugging Face |
|---------|------|-------|------------|-------------------|------------|-----------------------|
| **2.0.0** | 2026-12-31 | 150 | 10 | v2.0 (composite pondéré, normalisation ewe, contrôles de format complets) | `v2.0.0` | `v2.0.0` |
| **1.0.0** | 2026-06-24 | 107 | 10 | v1.0 (moyenne pondérée, méthodes de base) | `v1.0.0` | `v1.0.0` |

### Tests par catégorie

| Catégorie | Poids | v1.0.0 | v2.0.0 |
|-----------|-------|--------|--------|
| Compréhension Linguistique | 15% | 15 | 19 |
| Génération de Texte | 15% | 12 | 16 |
| Raisonnement | 12% | 12 | 17 |
| Traduction | 12% | 12 | 20 |
| Connaissance Culturelle | 10% | 10 | 14 |
| Suivi d'Instructions | 10% | 10 | 16 |
| Multi-tour | 8% | 8 | 11 |
| Agentique | 8% | 10 | 15 |
| Adaptation Stylistique | 5% | 8 | 10 |
| Robustesse | 5% | 10 | 12 |
| **Total** | **100%** | **107** | **150** |

Les poids des catégories sont identiques dans les deux versions : un ÈwéScore
de la v1.0.0 et un score de la v2.0.0 utilisent la même échelle. Mais les
tests ne sont pas identiques : 43 tests ont été ajoutés en v2.0.0. Les scores
v1.0.0 restent dans le leaderboard comme résultats historiques et sont marqués
v1.0.

### Ce qui change en 2.0.0

- 43 nouveaux tests sur l'assistance et l'inclusion numérique : aide aux
  personnes non alphabétisées, interface vocale, services publics, démarches
  administratives, mobile money, arnaques par SMS, codes secrets et factures.
- Moteur de scoring v2.0 : normalisation ewe tolérante, crédit partiel sur la
  correspondance exacte, QCM robuste, contrôles de format complets, score
  composite pondéré, détection des appels d'outils, gestion des erreurs, toutes
  les catégories sont exécutées.
- Nouveaux outils : `validate_tests.py`, `test_scoring.py`, `run_benchmark.py --validate`.
- `leaderboard.json` corrigé : 150 tests, version 2.0.0, compteurs par catégorie et poids.

### Obtenir une version précise

GitHub :

```bash
git clone --branch v1.0.0 https://github.com/joel710/EweBench.git
git clone --branch v2.0.0 https://github.com/joel710/EweBench.git
```

Hugging Face :

```python
from huggingface_hub import hf_hub_download

path = hf_hub_download(
    repo_id="Strive-ai/EweBench",
    repo_type="dataset",
    filename="leaderboard.json",
    revision="v1.0.0",  # ou "v2.0.0"
)
```

```bash
git clone https://huggingface.co/datasets/Strive-ai/EweBench
cd EweBench
git checkout v1.0.0
```

Les tags des deux plateformes pointent sur le commit exact de chaque version :
l'historique se vérifie avec `git log` et la liste des fichiers de chaque tag.
