import unittest

from main import get_response


class ChatbotResponseTests(unittest.TestCase):
    def test_greeting_is_case_insensitive(self):
        self.assertIn("Hello!", get_response("HELLO"))

    def test_greeting_ignores_trailing_punctuation(self):
        self.assertIn("Hello!", get_response("  HELLO!!! "))

    def test_help_explains_current_abilities(self):
        self.assertIn("say hello", get_response("help"))

    def test_help_question_is_matched(self):
        self.assertIn("say hello", get_response("What can you do?"))

    def test_name_prompt_identifies_eidos(self):
        self.assertIn("E-I-D-O-S", get_response("What is your name?"))

    def test_status_prompt_has_a_simple_reply(self):
        self.assertIn("simple rules", get_response("How are you?!"))

    def test_thanks_receives_a_reply(self):
        self.assertIn("You're welcome", get_response("THANK YOU!"))

    def test_goodbye_receives_a_reply(self):
        self.assertIn("Goodbye", get_response("bye"))

    def test_unknown_message_explains_the_limit(self):
        self.assertIn("simple rules", get_response("Tell me a story"))


if __name__ == "__main__":
    unittest.main()
