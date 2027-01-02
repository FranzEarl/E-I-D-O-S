import unittest

from ngram import NGramModel


class NGramModelTests(unittest.TestCase):
    def test_counts_unigrams_and_adjacent_bigrams(self):
        model = NGramModel("a b a b c")

        self.assertEqual({"a": 2, "b": 2, "c": 1}, model.unigram_counts)
        self.assertEqual({"b": 2}, model.bigram_counts["a"])
        self.assertEqual({"a": 1, "c": 1}, model.bigram_counts["b"])

    def test_prediction_prefers_context_then_falls_back_to_unigrams(self):
        model = NGramModel("a b a c")

        self.assertEqual("b", model.predict_next("A"))
        self.assertEqual("a", model.predict_next("missing"))
        self.assertEqual("a", model.predict_next())

    def test_generation_is_repeatable_for_the_same_seed(self):
        model = NGramModel("red blue red green blue red green")

        first = model.generate(12, seed=19, start="RED")
        second = model.generate(12, seed=19, start="red")

        self.assertEqual(first, second)
        self.assertEqual(12, len(first))
        self.assertEqual("red", first[0])

    def test_unseen_context_uses_unigram_counts(self):
        model = NGramModel("a b a c")

        self.assertEqual(["missing", "a"], model.generate(2, seed=1, start="missing"))

    def test_empty_model_and_zero_length_are_safe(self):
        model = NGramModel("")

        self.assertIsNone(model.predict_next())
        self.assertEqual([], model.generate(5))
        self.assertEqual([], NGramModel("a b").generate(0))

    def test_invalid_length_and_start_are_reported(self):
        model = NGramModel("a b")

        with self.assertRaisesRegex(ValueError, "length"):
            model.generate(-1)
        with self.assertRaisesRegex(ValueError, "exactly one word"):
            model.generate(2, start="two words")


if __name__ == "__main__":
    unittest.main()
