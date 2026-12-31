# Changelog

All published versions are listed here with their date, test count and git tag.
See [VERSIONS.md](VERSIONS.md) for the test count per category and how to
download a specific version.

## 2.0.0   2026-12-31   tag `v2.0.0`

### Cap franchi
- Suite portée de 107 à 150 tests, répartis sur les 10 catégories.
- 43 nouveaux tests sur l'assistance et l'inclusion numérique : non-lecteurs,
  interface vocale, services publics, démarches administratives, mobile money,
  factures, SMS et code secret.
- Les poids des catégories restent les mêmes, pour garder des scores comparables.

### Moteur de scoring
- Normalisation plus tolérante : casse, accents, ponctuation et lettres ewe
  sans diacritiques (ɖ, ɛ, ɔ, ƒ, ɣ, ŋ, ʋ).
- Correspondance exacte avec crédit partiel si la réponse est proche.
- QCM plus robuste : réponse en début de texte, format "Réponse : B", parenthèses.
- Contrôles de format complets : listes numérotées, nombre d'éléments,
  nombre de phrases, nombre de mots, interdiction du français, proverbes,
  clarification, arguments pour et contre, début imposé.
- Score composite pondéré : les mots-clés comptent plus que le style.
- Détection des appels d'outils par balise ou par nom d'outil.
- Nouvelle qualité ewe plus stable (densité de mots ewe, pénalité français).
- Nouveau résumé de rapport : taux de réussite et nombre total de tests.
- Toutes les catégories sont exécutées, même en cas d'erreur d'un test.
- Correction de la sauvegarde des résultats pour la comparaison de modèles.

### Outils et données
- `validate_tests.py` : validation de la structure, des identifiants, des
  compteurs et de `leaderboard.json`.
- `test_scoring.py` : tests unitaires du moteur de scoring.
- `leaderboard.json` corrigé : 150 tests, version 2.0.0, tests par catégorie,
  poids et axes de la version 2.
- Option `--validate` dans `run_benchmark.py`.
- `VERSIONS.md` : historique complet des versions et lien vers chaque tag.

### Tests par catégorie
19 / 16 / 17 / 20 / 14 / 16 / 11 / 15 / 10 / 12 pour un total de 150.

## 1.0.0   2026-06-24   tag `v1.0.0`

- Première version : 10 catégories, 107 tests, scoring pondéré (ÈwéScore).
- Tests par catégorie : 15 / 12 / 12 / 12 / 10 / 10 / 8 / 10 / 8 / 10.
- Publication du dépôt GitHub et du dataset Hugging Face.
