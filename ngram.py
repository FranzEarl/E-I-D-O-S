"""Explore unigram and bigram prediction on the sample text corpus."""

import argparse
from collections import Counter
from pathlib import Path
import random

from text_stats import DEFAULT_CORPUS, tokenize


class NGramModel:
    """Count single words and adjacent word pairs in a small text sample."""

    def __init__(self, text):
        tokens = [token.lower() for token in tokenize(text)]
        self.unigram_counts = Counter(tokens)
        self.bigram_counts = {}
        for previous, following in zip(tokens, tokens[1:]):
            self.bigram_counts.setdefault(previous, Counter())[following] += 1

    @staticmethod
    def _most_frequent(counts):
        if not counts:
            return None
        return min(counts, key=lambda word: (-counts[word], word))

    def predict_next(self, context=None):
        """Return the most frequent next word, falling back to unigram counts."""
        if context is not None:
            counts = self.bigram_counts.get(context.lower())
            if counts:
                return self._most_frequent(counts)
        return self._most_frequent(self.unigram_counts)

    @staticmethod
    def _sample(counts, generator):
        words = sorted(counts)
        return generator.choices(words, weights=[counts[word] for word in words], k=1)[0]

    def generate(self, length, seed=0, start=None):
        """Generate a seeded word sequence, using unigram counts for unseen contexts."""
        if length < 0:
            raise ValueError("length must not be negative")
        if length == 0 or not self.unigram_counts:
            return []

        generator = random.Random(seed)
        if start is None:
            sequence = [self._sample(self.unigram_counts, generator)]
        else:
            start_tokens = tokenize(start)
            if len(start_tokens) != 1:
                raise ValueError("start must contain exactly one word")
            sequence = [start_tokens[0].lower()]

        while len(sequence) < length:
            counts = self.bigram_counts.get(sequence[-1])
            if not counts:
                counts = self.unigram_counts
            sequence.append(self._sample(counts, generator))
        return sequence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "corpus",
        nargs="?",
        type=Path,
        default=DEFAULT_CORPUS,
        help="UTF-8 text file to analyze (defaults to the project sample corpus)",
    )
    parser.add_argument("--words", type=int, default=20, help="number of words to generate")
    parser.add_argument("--seed", type=int, default=7, help="random seed for repeatable output")
    parser.add_argument("--start", default="words", help="word to begin the generated sequence")
    args = parser.parse_args()

    model = NGramModel(args.corpus.read_text(encoding="utf-8"))
    prediction = model.predict_next(args.start)
    sample = model.generate(args.words, seed=args.seed, start=args.start)
    print(f"Unigram types: {len(model.unigram_counts)}")
    print(f"Bigram contexts: {len(model.bigram_counts)}")
    print(f"Most likely word after {args.start!r}: {prediction or '(none)'}")
    print(f"Sample (seed {args.seed}): {' '.join(sample) or '(no words)'}")


if __name__ == "__main__":
    main()
