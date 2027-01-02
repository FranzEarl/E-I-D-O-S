import tempfile
import unittest
from pathlib import Path

from evaluate import DATA_DIR, evaluate_examples, load_examples
from main import INTENTS


class EvaluationTests(unittest.TestCase):
    def test_bundled_development_and_held_out_examples_are_disjoint(self):
        development = load_examples(DATA_DIR / "development.csv")
        held_out = load_examples(DATA_DIR / "held_out.csv")

        self.assertTrue(development)
        self.assertTrue(held_out)
        self.assertEqual(set(INTENTS), {label for _, label in development})
        self.assertFalse(
            {message for message, _ in development}
            & {message for message, _ in held_out}
        )

    def test_metrics_count_correct_incorrect_and_fallback_predictions(self):
        metrics = evaluate_examples(
            [
                ("hello", "greeting"),
                ("Good morning", "greeting"),
                ("Tell me a story", "unknown"),
            ]
        )

        self.assertEqual((3, 2, 1), (
            metrics["total"],
            metrics["correct"],
            metrics["incorrect"],
        ))
        self.assertAlmostEqual(2 / 3, metrics["accuracy"])
        self.assertEqual(2, metrics["fallback_count"])
        self.assertAlmostEqual(2 / 3, metrics["fallback_rate"])
        self.assertEqual("unknown", metrics["results"][1]["predicted"])

    def test_empty_evaluation_has_zero_rates(self):
        metrics = evaluate_examples([])

        self.assertEqual(0, metrics["total"])
        self.assertEqual(0.0, metrics["accuracy"])
        self.assertEqual(0.0, metrics["fallback_rate"])

    def test_loader_rejects_unknown_intent_labels(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "examples.csv"
            path.write_text(
                "message,expected_intent\nhello,not-an-intent\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "unknown intent"):
                load_examples(path)


if __name__ == "__main__":
    unittest.main()
