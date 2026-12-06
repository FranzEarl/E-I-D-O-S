"""A tiny rule-based terminal chatbot for Project E-I-D-O-S."""


def get_response(message):
    """Choose a reply using a few rules written by us."""
    text = message.strip().lower()

    if text in {"hi", "hello", "hey"}:
        return "Hello! What would you like to talk about?"
    if text in {"help", "what can you do?"}:
        return "For now, I can greet you and answer a couple of simple prompts."
    if "your name" in text or text == "name":
        return "I'm E-I-D-O-S, a small program we're building step by step."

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
