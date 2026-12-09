import os
import unittest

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


if __name__ == "__main__":
    unittest.main()
