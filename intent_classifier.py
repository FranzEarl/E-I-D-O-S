"""A small multinomial Naive Bayes intent classifier implemented from scratch."""

from collections import Counter
import math

from main import INTENTS, tokenize


DEFAULT_MINIMUM_CONFIDENCE = 0.15


class NaiveBayesIntentClassifier:
    """Train word-count likelihoods and fall back when evidence is uncertain."""

    def __init__(self, alpha=1.0, minimum_confidence=DEFAULT_MINIMUM_CONFIDENCE):
        if not math.isfinite(alpha) or alpha <= 0:
            raise ValueError("alpha must be greater than zero")
        if not 0 <= minimum_confidence <= 1:
            raise ValueError("minimum_confidence must be between zero and one")
        self.alpha = alpha
        self.minimum_confidence = minimum_confidence
        self.class_counts = Counter()
        self.word_counts = {}
        self.vocabulary = set()
        self.total_words = Counter()
        self.is_trained = False

    def fit(self, examples):
        """Learn class and per-class word counts from (message, intent) pairs."""
        self.is_trained = False
        self.class_counts.clear()
        self.word_counts.clear()
        self.vocabulary.clear()
        self.total_words.clear()

        for message, intent in examples:
            if intent not in INTENTS:
                raise ValueError(f"unknown intent {intent!r}")
            words = tokenize(message)
            self.class_counts[intent] += 1
            counts = self.word_counts.setdefault(intent, Counter())
            counts.update(words)
            self.total_words[intent] += len(words)
            self.vocabulary.update(words)

        if not self.class_counts:
            raise ValueError("at least one training example is required")
        self.is_trained = True
        return self

    def predict_proba(self, message):
        """Return normalized class probabilities using add-alpha smoothing."""
        if not self.is_trained:
            raise ValueError("fit the classifier before prediction")

        words = Counter(word for word in tokenize(message) if word in self.vocabulary)
        vocabulary_size = len(self.vocabulary)
        document_count = sum(self.class_counts.values())
        scores = {}

        for intent in sorted(self.class_counts):
            score = math.log(self.class_counts[intent] / document_count)
            denominator = self.total_words[intent] + self.alpha * vocabulary_size
            counts = self.word_counts[intent]
            for word, count in words.items():
                likelihood = (counts[word] + self.alpha) / denominator
                score += count * math.log(likelihood)
            scores[intent] = score

        maximum = max(scores.values())
        probabilities = {
            intent: math.exp(score - maximum)
            for intent, score in scores.items()
        }
        total = sum(probabilities.values())
        return {intent: probability / total for intent, probability in probabilities.items()}

    def predict_with_confidence(self, message):
        """Return the best intent, or unknown when evidence is absent or weak."""
        if not self.is_trained:
            raise ValueError("fit the classifier before prediction")
        words = [word for word in tokenize(message) if word in self.vocabulary]
        if not words:
            return "unknown", 0.0

        probabilities = self.predict_proba(message)
        intent = min(probabilities, key=lambda label: (-probabilities[label], label))
        confidence = probabilities[intent]
        if confidence < self.minimum_confidence:
            return "unknown", confidence
        return intent, confidence

    def predict(self, message):
        """Return only the selected intent label."""
        return self.predict_with_confidence(message)[0]
