"""A tiny one-hidden-layer neural next-word model implemented with Python lists."""

import math
import random

from text_stats import tokenize


START_TOKEN = "<START>"
UNKNOWN_TOKEN = "<UNKNOWN>"


class TinyNextWordModel:
    """Predict a word from a short context using tanh, softmax, and SGD."""

    def __init__(
        self,
        context_size=2,
        hidden_size=12,
        learning_rate=0.05,
        epochs=100,
        seed=7,
    ):
        if context_size < 1:
            raise ValueError("context_size must be at least one")
        if hidden_size < 1:
            raise ValueError("hidden_size must be at least one")
        if not math.isfinite(learning_rate) or learning_rate <= 0:
            raise ValueError("learning_rate must be greater than zero")
        if epochs < 1:
            raise ValueError("epochs must be at least one")

        self.context_size = context_size
        self.hidden_size = hidden_size
        self.learning_rate = learning_rate
        self.epochs = epochs
        self.seed = seed
        self.is_trained = False

    def _context_indices(self, context):
        if context is None:
            words = []
        elif isinstance(context, str):
            words = [word.lower() for word in tokenize(context)]
        else:
            words = [str(word).lower() for word in context]

        words = words[-self.context_size:]
        words = [START_TOKEN] * (self.context_size - len(words)) + words
        return [
            self.input_word_index.get(word, self.input_word_index[UNKNOWN_TOKEN])
            for word in words
        ]

    def _forward(self, context_indices):
        hidden = []
        for hidden_index in range(self.hidden_size):
            value = self.hidden_bias[hidden_index]
            for slot, word_index in enumerate(context_indices):
                input_index = slot * len(self.input_words) + word_index
                value += self.input_weights[input_index][hidden_index]
            hidden.append(math.tanh(value))

        logits = [
            self.output_bias[word_index]
            + sum(hidden[h] * self.output_weights[h][word_index] for h in range(self.hidden_size))
            for word_index in range(len(self.output_words))
        ]
        maximum = max(logits)
        exponentials = [math.exp(logit - maximum) for logit in logits]
        total = sum(exponentials)
        return hidden, [value / total for value in exponentials]

    def _examples(self, tokens):
        examples = []
        for target_position, target in enumerate(tokens):
            context = tokens[max(0, target_position - self.context_size):target_position]
            context_indices = self._context_indices(context)
            examples.append((context_indices, self.output_word_index[target]))
        return examples

    def _average_loss(self, examples):
        if not examples:
            return 0.0
        total_loss = 0.0
        for context_indices, target_index in examples:
            _, probabilities = self._forward(context_indices)
            total_loss -= math.log(max(probabilities[target_index], 1e-12))
        return total_loss / len(examples)

    def fit(self, text):
        """Initialize and train model weights on tokens extracted from text."""
        self.is_trained = False
        tokens = [word.lower() for word in tokenize(text)]
        if not tokens:
            raise ValueError("training text must contain at least one word")

        self.output_words = sorted(set(tokens))
        self.output_word_index = {
            word: index for index, word in enumerate(self.output_words)
        }
        self.input_words = [START_TOKEN, UNKNOWN_TOKEN, *self.output_words]
        self.input_word_index = {
            word: index for index, word in enumerate(self.input_words)
        }
        examples = self._examples(tokens)
        self.training_tokens = tokens
        generator = random.Random(self.seed)

        input_limit = math.sqrt(
            6 / (self.context_size * len(self.input_words) + self.hidden_size)
        )
        output_limit = math.sqrt(
            6 / (self.hidden_size + len(self.output_words))
        )
        self.input_weights = [
            [generator.uniform(-input_limit, input_limit) for _ in range(self.hidden_size)]
            for _ in range(self.context_size * len(self.input_words))
        ]
        unknown_index = self.input_word_index[UNKNOWN_TOKEN]
        for slot in range(self.context_size):
            input_index = slot * len(self.input_words) + unknown_index
            # The training corpus has no unknown words, so keep this input neutral.
            self.input_weights[input_index] = [0.0] * self.hidden_size
        self.hidden_bias = [0.0] * self.hidden_size
        self.output_weights = [
            [generator.uniform(-output_limit, output_limit) for _ in self.output_words]
            for _ in range(self.hidden_size)
        ]
        self.output_bias = [0.0] * len(self.output_words)

        self.training_loss_before = self._average_loss(examples)
        for _ in range(self.epochs):
            generator.shuffle(examples)
            for context_indices, target_index in examples:
                hidden, probabilities = self._forward(context_indices)
                output_errors = probabilities[:]
                output_errors[target_index] -= 1.0
                hidden_errors = [
                    sum(
                        output_errors[word_index] * self.output_weights[hidden_index][word_index]
                        for word_index in range(len(self.output_words))
                    ) * (1.0 - hidden[hidden_index] ** 2)
                    for hidden_index in range(self.hidden_size)
                ]

                for hidden_index in range(self.hidden_size):
                    for word_index in range(len(self.output_words)):
                        self.output_weights[hidden_index][word_index] -= (
                            self.learning_rate
                            * hidden[hidden_index]
                            * output_errors[word_index]
                        )
                for word_index, error in enumerate(output_errors):
                    self.output_bias[word_index] -= self.learning_rate * error

                for slot, word_index in enumerate(context_indices):
                    if word_index == unknown_index:
                        continue
                    input_index = slot * len(self.input_words) + word_index
                    for hidden_index, error in enumerate(hidden_errors):
                        self.input_weights[input_index][hidden_index] -= (
                            self.learning_rate * error
                        )
                for hidden_index, error in enumerate(hidden_errors):
                    self.hidden_bias[hidden_index] -= self.learning_rate * error

        self.training_loss_after = self._average_loss(examples)
        self.is_trained = True
        return self

    def predict_proba(self, context=None):
        """Return a probability for each next word, in sorted vocabulary order."""
        if not self.is_trained:
            raise ValueError("fit the model before prediction")
        _, probabilities = self._forward(self._context_indices(context))
        return dict(zip(self.output_words, probabilities))

    def predict_next(self, context=None):
        """Return the most probable next word with alphabetical tie-breaking."""
        probabilities = self.predict_proba(context)
        return min(probabilities, key=lambda word: (-probabilities[word], word))

    def generate(self, length, seed=None, start=None):
        """Sample a sequence reproducibly, beginning with an optional known word."""
        if not self.is_trained:
            raise ValueError("fit the model before generation")
        if length < 0:
            raise ValueError("length must not be negative")
        if length == 0:
            return []

        generator = random.Random(self.seed if seed is None else seed)
        if start is None:
            counts = {word: 0 for word in self.output_words}
            for token in self.training_tokens:
                counts[token] += 1
            words = sorted(counts)
            sequence = [
                generator.choices(words, weights=[counts[word] for word in words], k=1)[0]
            ]
        else:
            start_words = tokenize(start)
            if len(start_words) != 1:
                raise ValueError("start must contain exactly one word")
            sequence = [start_words[0].lower()]

        while len(sequence) < length:
            probabilities = self.predict_proba(sequence)
            words = list(probabilities)
            sequence.append(
                generator.choices(
                    words,
                    weights=[probabilities[word] for word in words],
                    k=1,
                )[0]
            )
        return sequence
