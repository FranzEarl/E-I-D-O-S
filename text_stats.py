"""Explore simple word counts in a small text corpus."""

import argparse
from collections import Counter
from pathlib import Path
import re


DEFAULT_CORPUS = Path(__file__).parent / "data" / "sample_corpus.txt"
STOP_WORDS = frozenset(
    {
        "a", "an", "and", "are", "as", "be", "but", "by", "can", "do", "for",
        "from", "in", "is", "it", "may", "not", "of", "on", "or", "such",
        "than", "that", "the", "this", "to", "us", "we", "what", "while",
        "with",
    }
)


def tokenize(text):
    """Split text into case-preserving word tokens."""
    return re.findall(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?", text)


def analyze_text(text):
    """Count original tokens, normalized tokens, and tokens without stop words."""
    tokens = tokenize(text)
    normalized_tokens = [token.lower() for token in tokens]
    content_tokens = [token for token in normalized_tokens if token not in STOP_WORDS]
    return {
        "tokens": tokens,
        "raw_frequencies": Counter(tokens),
        "normalized_frequencies": Counter(normalized_tokens),
        "content_frequencies": Counter(content_tokens),
    }


def format_frequencies(frequencies, limit=5):
    """Format the most frequent terms with alphabetical tie-breaking."""
    ranked = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))[:limit]
    if not ranked:
        return "(none)"
    return ", ".join(f"{word} ({count})" for word, count in ranked)


def print_report(text, source):
    analysis = analyze_text(text)
    raw = analysis["raw_frequencies"]
    normalized = analysis["normalized_frequencies"]
    content = analysis["content_frequencies"]

    print(f"Corpus: {source}")
    print(f"Tokens: {len(analysis['tokens'])}")
    print(f"Raw vocabulary size (case-sensitive): {len(raw)}")
    print(f"Most common raw tokens: {format_frequencies(raw)}")
    print(f"Normalized vocabulary size: {len(normalized)}")
    print(f"Most common normalized words: {format_frequencies(normalized)}")
    print(f"After stop-word removal: {sum(content.values())} tokens, {len(content)} terms")
    print(f"Most common remaining words: {format_frequencies(content)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "corpus",
        nargs="?",
        type=Path,
        default=DEFAULT_CORPUS,
        help="UTF-8 text file to analyze (defaults to the project sample corpus)",
    )
    args = parser.parse_args()
    print_report(args.corpus.read_text(encoding="utf-8"), args.corpus)


if __name__ == "__main__":
    main()
