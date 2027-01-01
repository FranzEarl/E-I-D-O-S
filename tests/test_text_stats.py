import unittest

from text_stats import analyze_text, format_frequencies, tokenize


class TextStatsTests(unittest.TestCase):
    def test_tokenize_preserves_case_and_ignores_punctuation(self):
        self.assertEqual(["Words", "words", "Can't"], tokenize("Words, words! Can't."))

    def test_analysis_compares_raw_and_normalized_frequencies(self):
        analysis = analyze_text("Word word, WORD!")

        self.assertEqual(3, len(analysis["tokens"]))
        self.assertEqual(3, len(analysis["raw_frequencies"]))
        self.assertEqual({"word": 3}, analysis["normalized_frequencies"])

    def test_stop_word_removal_keeps_remaining_counts(self):
        analysis = analyze_text("The cat and the dog")

        self.assertEqual({"cat": 1, "dog": 1}, analysis["content_frequencies"])

    def test_empty_text_has_empty_frequencies(self):
        analysis = analyze_text("")

        self.assertEqual([], analysis["tokens"])
        self.assertFalse(analysis["normalized_frequencies"])
        self.assertEqual("(none)", format_frequencies(analysis["content_frequencies"]))

    def test_frequency_ties_are_sorted_alphabetically(self):
        self.assertEqual("apple (2), pear (2)", format_frequencies({"pear": 2, "apple": 2}))


if __name__ == "__main__":
    unittest.main()
