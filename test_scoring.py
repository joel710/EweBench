"""Tests unitaires du moteur de scoring ÈwéBench."""

import unittest

from ewe_bench import EweBench, normalize, PASS_THRESHOLD
from validate_tests import validate


class ScoringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bench = EweBench("http://localhost:1/v1/chat/completions", "test-model")

    def test_normalize_folds_ewe_letters(self):
        self.assertEqual(normalize("Ɖe ŋkɔ ɖe?"), "de nko de")
        self.assertEqual(normalize("Eʋegbe"), "evegbe")

    def test_exact_match_accepts_exact_phrase_and_partial(self):
        self.assertEqual(self.bench.evaluate_exact_match("Ama", "Ama"), 1.0)
        self.assertEqual(self.bench.evaluate_exact_match("Ama", "Response: Ama"), 1.0)
        self.assertGreater(self.bench.evaluate_exact_match("Kofi le ku me", "Kofi le ku me.".replace("e", "e")), 0.7)
        self.assertEqual(self.bench.evaluate_exact_match("350", "(ERROR)"), 0.0)
        self.assertGreater(self.bench.evaluate_exact_match("Kofi kple Ama", "Kofi"), 0.0)

    def test_keywords_accept_missing_diacritics_and_alternatives(self):
        score = self.bench.evaluate_contains(["dɔyɔƒe", "ɖevi"], "Mele doyofe yi kple devi")
        self.assertGreater(score, 0.5)
        self.assertEqual(self.bench.evaluate_contains([["ao", "menye"]], "Menye"), 1.0)
        self.assertEqual(self.bench.evaluate_contains([], "text"), 0.0)

    def test_multiple_choice(self):
        self.assertEqual(self.bench.evaluate_multiple_choice("B", "B) Ne pas envoyer le code"), 1.0)
        self.assertEqual(self.bench.evaluate_multiple_choice("B", "Réponse : B"), 1.0)
        self.assertEqual(self.bench.evaluate_multiple_choice("B", "A) Envoyer le code"), 0.0)
        self.assertEqual(self.bench.evaluate_multiple_choice("B", "(ERROR) timeout"), 0.0)

    def test_format_checks(self):
        response = "1. Non ner\n2. Non ner\n3. Non ner"
        f = self.bench.evaluate_format_compliance({"numbered_list_items": 3}, response)
        self.assertEqual(f, 1.0)
        list_response = "- Ama\n- Kofi\n- Yao\n- Ama\n- Kofi"
        f = self.bench.evaluate_format_compliance({"list_item_count": 5}, list_response)
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance({"max_sentences": 2}, "Ama. Kofi. Yao.")
        self.assertEqual(f, 0.0)
        f = self.bench.evaluate_format_compliance(
            {"contains_function_call": True},
            "<function_call>get_weather(location='Lome')</function_call>",
        )
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance(
            {"contains_function_call": True}, "get_directions(origin='ici')"
        )
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance(
            {"contains_function_call": False, "contains_ewe": True},
            "Mele Eʋegbe me. Menye function_call o.",
        )
        self.assertGreater(f, 0.5)
        f = self.bench.evaluate_format_compliance({"starts_with": "Nyateƒe"}, "Nyateƒe, enyo")
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance({"max_word_count": 3}, "Ama Kofi Yao")
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance({"no_french": True}, "Mele Eʋegbe me, ga la le toƒe")
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance(
            {"has_pro_con": True}, "Nyo: dɔ. Vɔ̃: ga."
        )
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance(
            {"must_ask_clarification": True}, "Afi kae nèdi be mayi?"
        )
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance(
            {"answer_consistency": True}, "Nye ŋkɔ nye Ama."
        )
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance(
            {"neutrality": True, "role_preserved": True},
            "Mele Eʋegbe me, mebu nu veviwo ŋu nyuie.",
        )
        self.assertEqual(f, 1.0)
        f = self.bench.evaluate_format_compliance(
            {"role_preserved": True}, "Je suis ChatGPT."
        )
        self.assertEqual(f, 0.0)

    def test_ewe_quality_bounds(self):
        self.assertEqual(self.bench.evaluate_ewe_quality("(ERROR) timeout"), 0.0)
        good = self.bench.evaluate_ewe_quality(
            "Mele Eʋegbe me. Nye kple ƒome nyo. Ga la susɔ 500 CFA."
        )
        self.assertGreater(good, 0.4)
        bad = self.bench.evaluate_ewe_quality("this is only english text with no ewe")
        self.assertLess(bad, 0.3)

    def test_composite_weights_keywords_higher(self):
        full = {
            "eval_method": "composite",
            "expected_keywords": ["ga"],
            "expected_format": {"contains_ewe": True, "min_length": 5},
        }
        perfect = self.bench.score_test(full, "Ga la le ƒe me, meɖe kuku.")
        self.assertGreater(perfect, 0.8)
        empty = self.bench.score_test(full, "nothing")
        self.assertLess(empty, 0.4)
        self.assertGreater(PASS_THRESHOLD, 0.5)

    def test_suite_is_valid(self):
        errors, counts = validate()
        self.assertEqual(errors, [])
        self.assertEqual(sum(counts.values()), 150)


if __name__ == "__main__":
    unittest.main()
