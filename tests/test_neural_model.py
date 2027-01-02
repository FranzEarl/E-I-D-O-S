import unittest

from neural_experiment import evaluate_next_words, split_tokens
from neural_model import TinyNextWordModel


class TinyNextWordModelTests(unittest.TestCase):
    def test_training_reduces_loss_on_a_repeating_toy_pattern(self):
        text = "red blue " * 20
        model = TinyNextWordModel(
            context_size=1,
            hidden_size=6,
            learning_rate=0.1,
            epochs=60,
            seed=3,
        ).fit(text)

        self.assertLess(model.training_loss_after, model.training_loss_before)
        self.assertEqual("blue", model.predict_next(["red"]))

    def test_training_and_generation_are_repeatable_with_same_seed(self):
        text = "red blue red green blue red green blue"
        first = TinyNextWordModel(epochs=20, seed=11).fit(text)
        second = TinyNextWordModel(epochs=20, seed=11).fit(text)

        self.assertEqual(first.predict_proba(["red", "blue"]), second.predict_proba(["red", "blue"]))
        self.assertEqual(first.generate(8, seed=5), second.generate(8, seed=5))

    def test_probabilities_are_normalized_and_prediction_uses_known_words(self):
        model = TinyNextWordModel(epochs=5, seed=2).fit("red blue green red blue")

        probabilities = model.predict_proba(["red", "blue"])

        self.assertAlmostEqual(1.0, sum(probabilities.values()))
        self.assertIn(model.predict_next(["red", "blue"]), {"red", "blue", "green"})

    def test_generation_handles_start_length_and_unseen_context(self):
        model = TinyNextWordModel(epochs=5, seed=2).fit("red blue green red blue")

        sample = model.generate(4, seed=3, start="UNSEEN")

        self.assertEqual(4, len(sample))
        self.assertEqual("unseen", sample[0])
        self.assertEqual([], model.generate(0))
        with self.assertRaisesRegex(ValueError, "length"):
            model.generate(-1)
        with self.assertRaisesRegex(ValueError, "exactly one word"):
            model.generate(2, start="two words")

    def test_model_requires_training_and_nonempty_text(self):
        model = TinyNextWordModel()
        with self.assertRaisesRegex(ValueError, "fit the model"):
            model.predict_next()
        with self.assertRaisesRegex(ValueError, "at least one word"):
            model.fit("")

    def test_configuration_is_validated(self):
        with self.assertRaisesRegex(ValueError, "context_size"):
            TinyNextWordModel(context_size=0)
        with self.assertRaisesRegex(ValueError, "hidden_size"):
            TinyNextWordModel(hidden_size=0)
        with self.assertRaisesRegex(ValueError, "learning_rate"):
            TinyNextWordModel(learning_rate=0)
        with self.assertRaisesRegex(ValueError, "epochs"):
            TinyNextWordModel(epochs=0)

    def test_holdout_and_evaluation_metrics(self):
        training, held_out = split_tokens("one two three four five", holdout_fraction=0.4)
        metrics = evaluate_next_words(training, held_out, lambda history: "four")

        self.assertEqual(["one", "two", "three"], training)
        self.assertEqual(["four", "five"], held_out)
        self.assertEqual((2, 1, 2, 0.0), (
            metrics["total"],
            metrics["correct"],
            metrics["unseen_targets"],
            metrics["known_target_accuracy"],
        ))

    def test_split_rejects_invalid_fraction_or_tiny_text(self):
        with self.assertRaisesRegex(ValueError, "holdout_fraction"):
            split_tokens("one two", holdout_fraction=1)
        with self.assertRaisesRegex(ValueError, "at least two"):
            split_tokens("one")


if __name__ == "__main__":
    unittest.main()
