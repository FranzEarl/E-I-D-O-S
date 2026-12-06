import unittest

from main import get_response


class ChatbotResponseTests(unittest.TestCase):
    def test_greeting_is_case_insensitive(self):
        self.assertIn("Hello!", get_response("HELLO"))

    def test_help_explains_current_abilities(self):
        self.assertIn("simple prompts", get_response("help"))

    def test_name_prompt_identifies_eidos(self):
        self.assertIn("E-I-D-O-S", get_response("What is your name?"))

    def test_unknown_message_explains_the_limit(self):
        self.assertIn("simple rules", get_response("Tell me a story"))


if __name__ == "__main__":
    unittest.main()
