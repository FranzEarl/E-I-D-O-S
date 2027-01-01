"""A tiny rule-based terminal chatbot for Project E-I-D-O-S."""

import re


class ConversationState:
    """Remember limited information for the duration of one conversation."""

    def __init__(self):
        self.name = None

    def reset(self):
        self.name = None


def tokenize(message):
    """Lowercase a message and split it into word tokens."""
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)?", message.lower())


def get_response(message, state=None):
    """Choose a reply, checking specific intents before general greetings."""
    if state is None:
        state = ConversationState()

    tokens = tokenize(message)

    name_match = re.search(r"\bmy name is ([a-z][a-z0-9'-]*)\b", message, re.IGNORECASE)
    if name_match:
        state.name = name_match.group(1)
        return f"Nice to meet you, {state.name}!"

    if "forget" in tokens and "name" in tokens:
        state.reset()
        return "I've forgotten the name I had stored."

    if "reset" in tokens:
        state.reset()
        return "I've reset the conversation state."

    if (
        ("remember" in tokens and "name" in tokens)
        or tokens == ["what", "is", "my", "name"]
        or tokens[-4:] == ["do", "you", "remember", "my", "name"]
    ):
        if state.name:
            return f"You told me your name is {state.name}."
        return "I don't know your name yet. You can tell me with 'my name is ...'."

    if (
        "help" in tokens
        or "commands" in tokens
        or tokens == ["what", "can", "you", "do"]
    ):
        return "You can say hello, ask for my name, say thanks, or type exit to leave."
    if tokens[-2:] == ["your", "name"] or tokens == ["name"]:
        return "I'm E-I-D-O-S, a small program we're building step by step."
    if tokens in (["how", "are", "you"], ["how's", "it", "going"]):
        return "I'm just a set of simple rules, but I'm ready to chat!"
    if "bye" in tokens or "goodbye" in tokens or tokens[-2:] == ["see", "you"]:
        return "Goodbye!"
    if "thanks" in tokens or "thx" in tokens or tokens[:2] == ["thank", "you"]:
        return "You're welcome!"
    if any(token in {"hi", "hello", "hey"} for token in tokens):
        return "Hello! What would you like to talk about?"

    return "I don't know how to answer that yet. I'm using simple rules, not learning from the conversation."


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
