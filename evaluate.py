"""Evaluate the rule-based chatbot against labeled example messages."""

import argparse
import csv
from pathlib import Path

from main import INTENTS, classify_intent


DATA_DIR = Path(__file__).parent / "data" / "evaluation"
LABELS = frozenset(INTENTS)
SPLITS = ("development", "held_out")


def load_examples(path):
    """Load and validate a CSV dataset with message and expected_intent columns."""
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["message", "expected_intent"]:
            raise ValueError(f"{path} must have message,expected_intent columns")

        examples = []
        for line_number, row in enumerate(reader, start=2):
            message = row["message"].strip()
            label = row["expected_intent"].strip()
            if not message:
                raise ValueError(f"{path}:{line_number}: message must not be empty")
            if label not in LABELS:
                raise ValueError(f"{path}:{line_number}: unknown intent {label!r}")
            examples.append((message, label))
    return examples


def evaluate_examples(examples):
    """Measure accuracy, fallback rate, and individual classification errors."""
    results = []
    for message, expected in examples:
        predicted = classify_intent(message)
        results.append(
            {
                "message": message,
                "expected": expected,
                "predicted": predicted,
                "correct": expected == predicted,
            }
        )

    total = len(results)
    correct = sum(result["correct"] for result in results)
    fallback_count = sum(result["predicted"] == "unknown" for result in results)
    return {
        "results": results,
        "total": total,
        "correct": correct,
        "incorrect": total - correct,
        "accuracy": correct / total if total else 0.0,
        "fallback_count": fallback_count,
        "fallback_rate": fallback_count / total if total else 0.0,
    }


def print_report(split, metrics):
    print(f"{split}: {metrics['correct']}/{metrics['total']} correct "
          f"({metrics['accuracy']:.0%}); {metrics['incorrect']} incorrect")
    print(f"  Fallbacks: {metrics['fallback_count']}/{metrics['total']} "
          f"({metrics['fallback_rate']:.0%})")
    errors = [result for result in metrics["results"] if not result["correct"]]
    if errors:
        print("  Errors:")
        for result in errors:
            print(
                f"    {result['message']!r}: expected {result['expected']}, "
                f"predicted {result['predicted']}"
            )
    else:
        print("  Errors: none")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--split",
        choices=(*SPLITS, "all"),
        default="all",
        help="dataset to run (defaults to both separate splits)",
    )
    args = parser.parse_args()
    splits = SPLITS if args.split == "all" else (args.split,)

    for split in splits:
        examples = load_examples(DATA_DIR / f"{split}.csv")
        print_report(split.replace("_", " "), evaluate_examples(examples))


if __name__ == "__main__":
    main()
