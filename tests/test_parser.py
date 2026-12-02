import os
import unittest
from unittest.mock import patch

from src.database import DatabaseRepository
from src.parser import ForumParser

PAGE = os.path.join(os.path.dirname(__file__), "forum_page.html")


class TestForumParser(unittest.TestCase):

    def setUp(self):
        with open(PAGE, encoding="utf-8") as file:
            self.html = file.read()
        self.parser = ForumParser()

    def test_parse_ids_and_names(self):
        comments = self.parser.parse_html(self.html)
        self.assertEqual(
            [(c["id"], c["name"]) for c in comments],
            [(200101, "liza_vas"), (200102, "mentor_pavel")],
        )

    def test_parse_message_with_html(self):
        comments = self.parser.parse_html(self.html)
        self.assertIn("<code>while True</code>", comments[0]["message"])
        self.assertNotIn("Отредактировано", comments[0]["message"])
        self.assertIn("<b>break</b>", comments[1]["message"])

    def test_parse_page_sends_user_agent(self):
        with patch("src.parser.requests.get") as get:
            get.return_value.text = self.html
            comments = self.parser.parse_page("https://python.su/forum/topic/1/")
        self.assertEqual(len(comments), 2)
        self.assertIn("User-Agent", get.call_args.kwargs["headers"])

    def test_save_to_db(self):
        repo = DatabaseRepository(":memory:")
        self.addCleanup(repo.connection.close)
        comments = self.parser.parse_html(self.html)

        self.assertEqual(self.parser.save_to_db(comments, repo), 2)
        self.assertEqual(self.parser.save_to_db(comments, repo), 2)
        self.assertEqual(repo.get_by_id(200102)["name"], "mentor_pavel")


if __name__ == "__main__":
    unittest.main()
