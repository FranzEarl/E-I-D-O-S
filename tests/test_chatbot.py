from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

from main import ConversationState, get_response, main, tokenize


class TokenizeTests(unittest.TestCase):
    def test_tokenize_lowercases_and_splits_punctuation(self):
        self.assertEqual(["hello", "e", "i", "d", "o", "s"], tokenize("Hello, E-I-D-O-S!"))


class ChatbotResponseTests(unittest.TestCase):
    def test_greeting_is_case_insensitive(self):
        self.assertIn("Hello!", get_response("HELLO"))

    def test_greeting_ignores_trailing_punctuation(self):
        self.assertIn("Hello!", get_response("  HELLO!!! "))

    def test_greeting_keyword_matches_in_a_sentence(self):
        self.assertIn("Hello!", get_response("Well, hello there!"))

    def test_help_takes_priority_over_a_greeting(self):
        self.assertIn("say hello", get_response("Hello, can you help me?"))

    def test_help_explains_current_abilities(self):
        self.assertIn("say hello", get_response("help"))

    def test_help_question_is_matched(self):
        self.assertIn("say hello", get_response("What can you do?"))

    def test_name_prompt_identifies_eidos(self):
        self.assertIn("E-I-D-O-S", get_response("What is your name?"))

    def test_name_phrase_matches_in_a_longer_sentence(self):
        self.assertIn("E-I-D-O-S", get_response("Please tell me your name!"))

    def test_name_takes_priority_over_a_greeting(self):
        self.assertIn("E-I-D-O-S", get_response("Hi, what is your name?"))

    def test_status_prompt_has_a_simple_reply(self):
        self.assertIn("simple rules", get_response("How are you?!"))

    def test_thanks_receives_a_reply(self):
        self.assertIn("You're welcome", get_response("THANK YOU!"))

    def test_thanks_keyword_matches_in_a_sentence(self):
        self.assertIn("You're welcome", get_response("Thanks so much"))

    def test_goodbye_receives_a_reply(self):
        self.assertIn("Goodbye", get_response("bye"))

    def test_goodbye_takes_priority_over_thanks(self):
        self.assertIn("Goodbye", get_response("Thanks, goodbye!"))

    def test_partial_keyword_matches_stay_unknown(self):
        self.assertIn("I don't know how", get_response("They helped me"))

    def test_unknown_message_explains_the_limit(self):
        self.assertIn("simple rules", get_response("Tell me a story"))


class ConversationStateTests(unittest.TestCase):
    def test_remembers_a_name_in_the_same_conversation(self):
        state = ConversationState()

        response = get_response("My name is Ada", state)
        self.assertIn("Nice to meet you, Ada", response)
        self.assertIn("Ada", get_response("What is my name?", state))

    def test_missing_name_is_explained(self):
        state = ConversationState()

        self.assertIn("don't know your name", get_response("What is my name?", state))

    def test_changed_name_replaces_the_previous_name(self):
        state = ConversationState()
        get_response("My name is Ada", state)

        get_response("My name is Grace", state)

        self.assertIn("Grace", get_response("What is my name?", state))
        self.assertNotIn("Ada", get_response("What is my name?", state))

    def test_forget_name_clears_state(self):
        state = ConversationState()
        get_response("My name is Ada", state)

        response = get_response("Forget my name", state)

        self.assertIn("forgotten", response)
        self.assertIn("don't know", get_response("What is my name?", state))

    def test_reset_clears_state(self):
        state = ConversationState()
        get_response("My name is Ada", state)

        response = get_response("Reset", state)

        self.assertIn("reset", response)
        self.assertIn("don't know", get_response("What is my name?", state))


class ChatbotLoopTests(unittest.TestCase):
    def run_chat(self, inputs):
        output = StringIO()
        with patch("builtins.input", side_effect=inputs), redirect_stdout(output):
            main()
        return output.getvalue()

    def test_blank_input_is_ignored(self):
        output = self.run_chat(["", "   ", "hello", "exit"])

        self.assertEqual(1, output.count("E-I-D-O-S: Hello!"))
        self.assertIn("E-I-D-O-S: Goodbye!", output)

    def test_exit_and_quit_end_the_conversation(self):
        for command in ("exit", "  QUIT  "):
            with self.subTest(command=command):
                output = self.run_chat([command])
                self.assertIn("E-I-D-O-S: Goodbye!", output)
                self.assertNotIn("I don't know how to answer", output)

    def test_end_of_file_ends_the_conversation(self):
        output = StringIO()
        with patch("builtins.input", side_effect=EOFError), redirect_stdout(output):
            main()

        self.assertIn("E-I-D-O-S: Goodbye!", output.getvalue())

    def test_name_state_persists_across_loop_messages(self):
        output = self.run_chat(
            ["My name is Ada", "What is my name?", "Forget my name", "What is my name?", "exit"]
        )

        self.assertIn("Nice to meet you, Ada", output)
        self.assertEqual(1, output.count("I don't know your name"))
        self.assertIn("forgotten", output)


if __name__ == "__main__":
    unittest.main()
