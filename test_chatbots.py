import unittest
from unittest.mock import patch
from urllib.error import URLError

from chatbots import ROOT, answer


class ChatbotTests(unittest.TestCase):
    def test_questions_open_the_right_section(self):
        cases_for_project = {'Explain a for loop.': 'loop', 'How do dictionaries work?': 'dict', 'How do I add an item to a list?': 'list', 'Explain a parameter': 'function'}
        project = "basic-tutor"
        for question, key in cases_for_project.items():
            with self.subTest(question=question):
                response = answer(project, question)
                self.assertEqual(response["topic"], key)
                path, anchor = response["source"]["url"].split("#")
                self.assertIn(f'id="{anchor}"', (ROOT / project / path).read_text())

    def test_quiz_and_feedback(self):
        quiz = answer("basic-tutor", "Quiz me on lists")
        self.assertEqual(quiz["practice"], "list")
        retry = answer("basic-tutor", "plum", quiz["topic"], quiz["practice"])
        self.assertEqual(retry["practice"], "list")
        success = answer("basic-tutor", "pear", retry["topic"], retry["practice"])
        self.assertIn("Correct", success["answer"])
        self.assertEqual(success["practice"], "")

    def test_unknown_topic(self):
        self.assertIsNone(answer("basic-tutor", "distance to Jupiter?")["source"])

    @patch("chatbots.explain", side_effect=URLError("offline"))
    def test_model_offline(self, _):
        result = answer("basic-tutor", 'Explain a for loop.', generate=True)
        self.assertIn("unavailable", result["mode"])
        self.assertEqual(result["topic"], "loop")
