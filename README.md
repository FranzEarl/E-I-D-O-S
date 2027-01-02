# E-I-D-O-S

**Built from curiosity. Developed through understanding.**

E-I-D-O-S is a from-scratch learning project exploring how conversational programs work. We will build it gradually and make each part understandable before adding more.

## First milestone: a tiny terminal chatbot

Version 0.1 reads messages in the terminal and uses a few hand-written rules to choose replies. It can greet you, explain its limited abilities, and identify itself. It does not learn, understand language, or use an AI service; those limits are part of what this first step helps us see.

### Run it

With Python installed, open a terminal in this folder and run:

```text
python main.py
```

Type `help` for a hint. It also recognizes greetings, questions about its name,
status prompts, and thanks. Matching ignores letter case and punctuation.
During one conversation, you can say `My name is Ada`, ask `What is my name?`,
or say `forget my name` to clear that stored name. A `reset` command clears the
stored state as well. State remains in memory only and is cleared when the
program closes. Type `exit` or `quit` to close the program.

## Explore a sample text corpus

Run the separate statistics experiment with:

```text
python text_stats.py
```

It reports token totals, case-sensitive and lowercased word frequencies, and a
small stop-word-removal comparison. You can provide another UTF-8 text file as
an optional argument. The bundled original sample text and its usage terms are
documented in [`data/README.md`](data/README.md). Stop-word removal is only an
experiment: it discards words that can carry grammatical and contextual
information.

## Evaluate the rule-based chatbot

Run the labeled examples with:

```text
python evaluate.py
```

The report keeps development examples separate from held-out examples and
compares the rules with a from-scratch Naive Bayes classifier trained on the
development split. It shows accuracy, fallback rate, and individual errors.
To run only the held-out set, use `python evaluate.py --split held_out`.
Adjust the model's uncertainty cutoff with `--minimum-confidence` (default
`0.15`); choose that cutoff using development examples, not the held-out set.

On the current bundled examples, the rules score 21/21 on development and 10/18
on held-out examples. Naive Bayes scores 20/21 on its training examples and
9/18 on held-out examples. The model falls back less often (8/18 versus 14/18
for the rules), but it also confidently mislabels an unknown question as help.
Examples such as “Good morning!” and “Take care” show how both approaches miss
alternate wording. These tiny, hand-written sets illustrate measurement; they
do not estimate real-world performance, and the model's posterior scores are
not calibrated confidence estimates.

## Explore word prediction with n-grams

Run the next-word and short-sequence experiment with:

```text
python ngram.py
```

The program counts individual words (unigrams) and adjacent word pairs
(bigrams), predicts the most common next word for a context, then samples a
short sequence. Use `--seed` to make the sample repeatable, `--start` to pick
its first word, or provide a different UTF-8 corpus path. If a context was not
seen in the corpus, generation falls back to unigram frequencies.

Unlike the rule-based chatbot's hand-written reply selection, this experiment
chooses words from observed counts. It does not model sentence boundaries or
meaning, so short samples can be repetitive or incoherent.

## Experiment with a tiny neural word model

Run the from-scratch neural experiment with:

```text
python neural_experiment.py
```

It trains a small one-hidden-layer network to predict a word from the previous
two words. The code implements tanh, softmax, cross-entropy loss, and
backpropagation with standard-library Python lists. It trains on the first 80%
of the corpus tokens, compares next-word accuracy against the bigram model on
the remaining 20%, reports training loss before and after, and prints seeded
sample sequences from both models. Use `--seed` or `--epochs` to vary the
repeatable experiment.

On the bundled tiny corpus, neither model predicts any of the 19 held-out next
words correctly; 13 were absent from training, and neither model gets any of
the other six right. The network's training loss drops from about 4.0 to 0.1,
illustrating that fitting training data does not guarantee useful predictions
on new text. The corpus is too small for a meaningful performance claim.

## What to learn from this version

- `input()` reads a message and `print()` displays a reply.
- A `while` loop keeps the conversation going.
- `tokenize()` lowercases a message and splits it into words before the rules look for keywords and phrases.
- `if` statements match known words and phrases; rule order decides which reply wins when intents overlap.
- Functions give the conversation and reply rules clear jobs.
- `text_stats.py` counts words in a corpus separately from the interactive chatbot.
- `evaluate.py` compares rules and a trained Naive Bayes intent classifier on labeled examples.
- `intent_classifier.py` learns bag-of-words class probabilities and can fall back when confidence is low.
- `ngram.py` predicts and samples words from observed unigram and bigram counts.
- `neural_model.py` implements a tiny next-word neural network and its training loop.

## Learning path

We will move forward at a comfortable pace: improve the rules, explore how text
can be split into tokens, learn simple statistics and text prediction, then
build small learning models. See the [detailed learning roadmap](ROADMAP.md) for
milestones, prerequisites, and completion goals.

## Checks

Run the project's standard-library test suite locally with:

```text
python -m unittest discover -s tests -v
```

GitHub Actions runs this suite and checks Python syntax for pull requests and pushes to `main` and `development`.
