import unittest

from intent_classifier import NaiveBayesIntentClassifier


class NaiveBayesIntentClassifierTests(unittest.TestCase):
    def make_classifier(self, **kwargs):
        return NaiveBayesIntentClassifier(**kwargs).fit(
            [
                ("hello hi", "greeting"),
                ("hello there", "greeting"),
                ("goodbye bye", "goodbye"),
                ("tell me a story", "unknown"),
            ]
        )

    def test_learns_intents_from_word_counts(self):
        classifier = self.make_classifier()

        self.assertEqual("greeting", classifier.predict("hello"))
        self.assertEqual("goodbye", classifier.predict("bye"))
        self.assertEqual("unknown", classifier.predict("tell me a story"))

    def test_probabilities_are_normalized(self):
        probabilities = self.make_classifier().predict_proba("hello")

        self.assertAlmostEqual(1.0, sum(probabilities.values()))
        self.assertEqual("greeting", max(probabilities, key=probabilities.get))

    def test_unseen_words_and_weak_predictions_fall_back(self):
        classifier = self.make_classifier(minimum_confidence=1.0)

        self.assertEqual(("unknown", 0.0), classifier.predict_with_confidence("completely novel"))
        intent, confidence = classifier.predict_with_confidence("hello")
        self.assertEqual("unknown", intent)
        self.assertLess(confidence, 1.0)

    def test_word_order_does_not_change_bag_of_words_prediction(self):
        classifier = self.make_classifier()

        self.assertEqual(classifier.predict("hello hi"), classifier.predict("hi hello"))

    def test_fit_requires_known_labels_and_training_examples(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            NaiveBayesIntentClassifier().fit([])
        with self.assertRaisesRegex(ValueError, "unknown intent"):
            NaiveBayesIntentClassifier().fit([("hello", "not-an-intent")])

    def test_classifier_must_be_trained_before_prediction(self):
        with self.assertRaisesRegex(ValueError, "fit the classifier"):
            NaiveBayesIntentClassifier().predict("hello")

    def test_configuration_is_validated(self):
        with self.assertRaisesRegex(ValueError, "alpha"):
            NaiveBayesIntentClassifier(alpha=0)
        with self.assertRaisesRegex(ValueError, "alpha"):
            NaiveBayesIntentClassifier(alpha=float("inf"))
        with self.assertRaisesRegex(ValueError, "minimum_confidence"):
            NaiveBayesIntentClassifier(minimum_confidence=1.1)


if __name__ == "__main__":
    unittest.main()
