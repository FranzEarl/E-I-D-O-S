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

## What to learn from this version

- `input()` reads a message and `print()` displays a reply.
- A `while` loop keeps the conversation going.
- `tokenize()` lowercases a message and splits it into words before the rules look for keywords and phrases.
- `if` statements match known words and phrases; rule order decides which reply wins when intents overlap.
- Functions give the conversation and reply rules clear jobs.
- `text_stats.py` counts words in a corpus separately from the interactive chatbot.

## Learning path

We will move forward at a comfortable pace: improve the rules, explore how text
can be split into tokens, learn simple statistics and text prediction, then
build small learning models. See the [detailed learning roadmap](ROADMAP.md) for
milestones, prerequisites, and completion goals.

## Checks

Run the chatbot's small standard-library test suite locally with:

```text
python -m unittest discover -s tests -v
```

GitHub Actions runs this suite and checks Python syntax for pull requests and pushes to `main` and `development`.
