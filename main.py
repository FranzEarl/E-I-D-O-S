"""A tiny rule-based terminal chatbot for Project E-I-D-O-S."""

import re


INTENTS = (
    "name_set",
    "name_forget",
    "reset",
    "name_query",
    "help",
    "name",
    "status",
    "goodbye",
    "thanks",
    "greeting",
    "unknown",
)


class ConversationState:
    """Remember limited information for the duration of one conversation."""

    def __init__(self):
        self.name = None

    def reset(self):
        self.name = None


def tokenize(message):
    """Lowercase a message and split it into word tokens."""
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)?", message.lower())


def classify_intent(message, state=None):
    """Return the first matching rule's intent, preserving the documented priority."""
    if state is None:
        state = ConversationState()

    tokens = tokenize(message)

    name_match = re.search(r"\bmy name is ([a-z][a-z0-9'-]*)\b", message, re.IGNORECASE)
    if name_match:
        state.name = name_match.group(1)
        return "name_set"

    if "forget" in tokens and "name" in tokens:
        state.reset()
        return "name_forget"

    if "reset" in tokens:
        state.reset()
        return "reset"

    if (
        ("remember" in tokens and "name" in tokens)
        or tokens == ["what", "is", "my", "name"]
        or tokens[-4:] == ["do", "you", "remember", "my", "name"]
    ):
        return "name_query"

    if (
        "help" in tokens
        or "commands" in tokens
        or tokens == ["what", "can", "you", "do"]
    ):
        return "help"
    if tokens[-2:] == ["your", "name"] or tokens == ["name"]:
        return "name"
    if tokens in (["how", "are", "you"], ["how's", "it", "going"]):
        return "status"
    if "bye" in tokens or "goodbye" in tokens or tokens[-2:] == ["see", "you"]:
        return "goodbye"
    if "thanks" in tokens or "thx" in tokens or tokens[:2] == ["thank", "you"]:
        return "thanks"
    if any(token in {"hi", "hello", "hey"} for token in tokens):
        return "greeting"

    return "unknown"


def get_response(message, state=None):
    """Choose a reply using the matching intent and current conversation state."""
    if state is None:
        state = ConversationState()

    intent = classify_intent(message, state)
    if intent == "name_set":
        return f"Nice to meet you, {state.name}!"
    if intent == "name_forget":
        return "I've forgotten the name I had stored."
    if intent == "reset":
        return "I've reset the conversation state."
    if intent == "name_query":
        if state.name:
            return f"You told me your name is {state.name}."
        return "I don't know your name yet. You can tell me with 'my name is ...'."

    responses = {
        "help": "You can say hello, ask for my name, say thanks, or type exit to leave.",
        "name": "I'm E-I-D-O-S, a small program we're building step by step.",
        "status": "I'm just a set of simple rules, but I'm ready to chat!",
        "goodbye": "Goodbye!",
        "thanks": "You're welcome!",
        "greeting": "Hello! What would you like to talk about?",
        "unknown": "I don't know how to answer that yet. I'm using simple rules, not learning from the conversation.",
    }
    return responses[intent]


def main():
    print("E-I-D-O-S v0.1 — a small learning project")
    print("Type 'help' to see what I can do, or 'exit' to leave.")
    state = ConversationState()

    while True:
        try:
            message = input("You: ")
        except EOFError:
            print("\nE-I-D-O-S: Goodbye!")
            break

        if message.strip().lower() in {"exit", "quit"}:
            print("E-I-D-O-S: Goodbye!")
            break

        if not message.strip():
            continue

        print("E-I-D-O-S:", get_response(message, state))


if __name__ == "__main__":
    main()
