"""A tiny rule-based terminal chatbot for Project E-I-D-O-S."""

import re


def tokenize(message):
    """Lowercase a message and split it into word tokens."""
    return re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)?", message.lower())


def get_response(message):
    """Choose a reply, checking specific intents before general greetings."""
    tokens = tokenize(message)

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

        print("E-I-D-O-S:", get_response(message))


if __name__ == "__main__":
    main()
