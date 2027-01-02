"""Compare a tiny neural next-word model with a word bigram baseline."""

import argparse
from pathlib import Path

from ngram import NGramModel
from neural_model import TinyNextWordModel
from text_stats import DEFAULT_CORPUS, tokenize


def split_tokens(text, holdout_fraction=0.2):
    """Reserve the final fraction of tokens for a simple sequential holdout."""
    if not 0 < holdout_fraction < 1:
        raise ValueError("holdout_fraction must be between zero and one")
    tokens = [word.lower() for word in tokenize(text)]
    if len(tokens) < 2:
        raise ValueError("text must contain at least two words")
    split_at = min(len(tokens) - 1, max(1, int(len(tokens) * (1 - holdout_fraction))))
    return tokens[:split_at], tokens[split_at:]


def evaluate_next_words(training_tokens, held_out_tokens, predictor):
    """Measure top-one accuracy while revealing prior held-out words in order."""
    history = list(training_tokens)
    results = []
    vocabulary = set(training_tokens)
    for expected in held_out_tokens:
        predicted = predictor(history)
        results.append(
            {
                "expected": expected,
                "predicted": predicted,
                "correct": expected == predicted,
                "in_vocabulary": expected in vocabulary,
            }
        )
        history.append(expected)

    total = len(results)
    correct = sum(result["correct"] for result in results)
    known_results = [result for result in results if result["in_vocabulary"]]
    known_correct = sum(result["correct"] for result in known_results)
    return {
        "results": results,
        "total": total,
        "correct": correct,
        "accuracy": correct / total if total else 0.0,
        "known_target_count": len(known_results),
        "known_target_accuracy": (
            known_correct / len(known_results) if known_results else 0.0
        ),
        "unseen_targets": sum(not result["in_vocabulary"] for result in results),
    }


def print_report(name, metrics):
    print(
        f"{name}: {metrics['correct']}/{metrics['total']} next words correct "
        f"({metrics['accuracy']:.0%}); {metrics['unseen_targets']} held-out words "
        "were absent from training"
    )
    print(
        f"  In-vocabulary accuracy: {metrics['known_target_accuracy']:.0%} "
        f"({metrics['known_target_count']} targets)"
    )
    errors = [result for result in metrics["results"] if not result["correct"]]
    if errors:
        examples = ", ".join(
            f"{item['expected']}→{item['predicted']}" for item in errors[:5]
        )
        print(f"  First prediction errors (expected→predicted): {examples}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "corpus",
        nargs="?",
        type=Path,
        default=DEFAULT_CORPUS,
        help="UTF-8 text file (defaults to the project sample corpus)",
    )
    parser.add_argument("--seed", type=int, default=7, help="random seed for reproducibility")
    parser.add_argument("--epochs", type=int, default=100, help="neural training passes")
    args = parser.parse_args()

    try:
        training_tokens, held_out_tokens = split_tokens(
            args.corpus.read_text(encoding="utf-8")
        )
        neural_model = TinyNextWordModel(epochs=args.epochs, seed=args.seed).fit(
            " ".join(training_tokens)
        )
    except ValueError as error:
        parser.error(str(error))

    training_text = " ".join(training_tokens)
    ngram_model = NGramModel(training_text)

    def predict_ngram(history):
        context = history[-1] if history else None
        return ngram_model.predict_next(context)

    ngram_metrics = evaluate_next_words(training_tokens, held_out_tokens, predict_ngram)
    neural_metrics = evaluate_next_words(
        training_tokens,
        held_out_tokens,
        lambda history: neural_model.predict_next(history[-neural_model.context_size:]),
    )

    print(
        f"Sequential split: {len(training_tokens)} training words, "
        f"{len(held_out_tokens)} held-out words"
    )
    print(
        f"Neural training loss: {neural_model.training_loss_before:.3f} → "
        f"{neural_model.training_loss_after:.3f} "
        f"({args.epochs} epochs, seed {args.seed})"
    )
    print(
        f"Network: {neural_model.context_size}-word context, "
        f"{neural_model.hidden_size} hidden units"
    )
    print_report("Bigram baseline", ngram_metrics)
    print_report("Neural model", neural_metrics)

    start = training_tokens[-1]
    print(f"Bigram sample: {' '.join(ngram_model.generate(20, seed=args.seed, start=start))}")
    print(f"Neural sample: {' '.join(neural_model.generate(20, seed=args.seed, start=start))}")


if __name__ == "__main__":
    main()
