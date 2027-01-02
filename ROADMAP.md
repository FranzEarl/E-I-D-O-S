# E-I-D-O-S learning roadmap

E-I-D-O-S is a long-term, from-scratch learning project about how conversational
programs work. This roadmap breaks that goal into milestones that can be built,
run, tested, and understood one at a time.

There are no target dates. The order is a suggested learning sequence, not a
promise to build every optional feature. Each milestone should stay small enough
to explain, and the project should keep working as it grows.

## Guiding principles

- Prefer understandable experiments over complexity or scale.
- Keep a simple baseline so new approaches can be compared with something known.
- Explain what a program can and cannot do; matching text is not the same as
  understanding it.
- Test behavior and failure cases, not just whether code runs.
- Start with the Python standard library. Add dependencies only when they help
  teach a concept that would otherwise be distracting to implement.
- Use small, appropriately licensed example data. Do not collect personal
  conversations or treat private user messages as training data.
- Keep the terminal interface useful throughout the learning path.

## Starting point

**Status: in progress**

The current version is a standard-library Python terminal chatbot. It reads
messages in a loop, tokenizes text, matches a few keywords and phrases, and
returns a clear fallback for messages it does not recognize. It does not learn
from the conversation or use an AI service.

The tests cover tokenization, supported replies, and the unknown-message
fallback. Separate standard-library experiments report statistics for a small,
project-authored corpus, evaluate the rule-based intents against labeled
examples, predict short word sequences from n-gram counts, and compare the
rules with a simple Naive Bayes intent classifier. A small neural word model
also trains and compares next-word predictions with a bigram baseline.

## Milestones

### 1. Make the rule-based chatbot reliable

**Status: complete**

**Goal:** Understand the limits of hand-written rules and make their behavior
predictable as the list of supported phrases grows.

**Work:**

- Exercise the input loop: blank input, `exit`/`quit`, and end-of-file.
- Check how overlapping keywords are handled and make rule priority intentional.
- Add examples for recognized and unrecognized phrasing, including false
  matches that should remain unknown.
- Keep the fallback useful and truthful about the chatbot's limits.
- Refactor rule definitions only if doing so makes them easier to read or test.

**Complete when:** The terminal loop and every supported rule have focused tests,
ambiguous matches have documented outcomes, and unknown input still receives a
clear fallback.

### 2. Add small, explicit conversation state

**Depends on:** Milestone 1
**Status: complete**

**Goal:** Learn the difference between a stateless reply function and a
conversation that remembers information temporarily.

**Work:**

- Introduce a small conversation-state object, separate from text matching.
- Add one limited example, such as remembering a name after the user provides
  it.
- Define how state is cleared when a conversation ends or is reset.
- Test sequences of messages, including missing or changed information.
- Keep state in memory; do not silently save personal conversation data.

**Complete when:** A multi-turn behavior works, its state transitions and reset
behavior are tested, and the program explains what it remembers.

### 3. Explore text data and simple statistics

**Depends on:** Milestone 1
**Status: complete**

**Goal:** Move from hand-written examples to measuring patterns in a small text
collection.

**Work:**

- Create a tiny, documented sample corpus from project-authored or
  appropriately licensed text.
- Count tokens and inspect vocabulary size and word frequencies.
- Compare raw counts with normalized counts, such as lowercased words.
- Try stop-word removal as an experiment; document what information it loses.
- Keep corpus-loading and statistics code separate from the interactive loop.

**Complete when:** A repeatable command can report basic corpus statistics and
the corpus source and usage terms are recorded.

### 4. Learn how to evaluate a text system

**Depends on:** Milestone 3
**Status: complete**

**Goal:** Measure behavior against examples that were not used to write or tune
the rules.

**Work:**

- Create a small labeled set of example messages and expected intent or outcome.
- Separate examples used for development from held-out evaluation examples.
- Measure simple quantities such as correct classifications, incorrect
  classifications, and unknown/fallback rates.
- Keep a few representative failures for discussion and regression tests.
- Compare changes with the current rule-based baseline.

**Complete when:** Results can be reproduced, the split is explicit, and
limitations are discussed alongside the numbers.

### 5. Build a tiny n-gram text model

**Depends on:** Milestones 3 and 4
**Status: complete**

**Goal:** See how word frequency and local context can predict text without
claiming to understand meaning.

**Work:**

- Start with unigram and bigram counts from the sample corpus.
- Predict likely next words and generate short sequences.
- Add a simple response for unseen contexts, then compare alternatives.
- Make randomness controllable with a seed so examples and tests are
  reproducible.
- Inspect repetitive, incoherent, and data-dependent outputs.

**Complete when:** The model can be trained and sampled from a small corpus, its
behavior is tested, and its output is compared with the rule-based baseline.

### 6. Train a classical intent classifier

**Depends on:** Milestone 4
**Status: complete**

**Goal:** Learn how a model can assign messages to a small set of intents, and
how that differs from manually written rules.

**Work:**

- Define a small intent dataset with examples for each intent and an unknown
  category.
- Implement a simple bag-of-words representation.
- Build a Naive Bayes classifier in small steps before considering a library
  implementation.
- Compare predictions with the hand-written rules on held-out examples.
- Add a confidence or uncertainty threshold so weak predictions can fall back
  instead of pretending to be certain.

**Complete when:** Training, prediction, evaluation, and the unknown case are
  separate and testable, and model errors can be inspected.

### 7. Experiment with a very small neural model

**Depends on:** Milestones 3, 4, and 5
**Status: complete**

**Goal:** Understand the basic training loop and learn what a small neural model
  can and cannot do.

**Work:**

- Begin with a tiny character- or word-level prediction task.
- Learn about vectors, parameters, loss, gradients, and optimization in
  isolation before combining them.
- Train on deliberately small data and inspect both training examples and
  generated output.
- Compare with the n-gram model using the same data and evaluation setup.
- Only after a from-scratch experiment, consider a framework to reduce
  implementation overhead for a follow-up comparison.

**Complete when:** The training loop is understandable, experiments are
  repeatable, and results are evaluated rather than judged by a few cherry-picked
  samples.

### 8. Improve the project as a usable learning tool

**Depends on:** Earlier milestones as needed
**Status: next**

**Goal:** Make it easy to run and inspect experiments without hiding how they
  work.

**Possible work:**

- Organize modules when the code has enough concepts to justify it.
- Add command-line options for selecting an experiment or sample corpus.
- Improve error messages and document setup and test commands.
- Add lightweight packaging only if it makes the learning workflow easier.
- Consider a graphical interface or deployment only after the core experiments
  are understandable and tested.

**Complete when:** A new learner can set up the project, run its tests, select an
  experiment, and find an explanation of what that experiment demonstrates.

## Suggested immediate sequence

1. Make it easy to select and run the project's separate experiments.
2. Organize modules only where that makes the concepts clearer.
3. Keep setup, testing, and model limitations easy to find.

The roadmap should be revised as experiments raise new questions. A milestone
can be split, reordered, or dropped when that makes the learning process clearer.
