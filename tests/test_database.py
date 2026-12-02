import sqlite3
import unittest

from src.database import DatabaseRepository


class TestDatabaseRepository(unittest.TestCase):

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")
        self.repo.add(1, "liza_vas", "<p>Привет</p>")

    def tearDown(self):
        self.repo.connection.close()

    def test_add_success(self):
        self.assertTrue(self.repo.add(2, "pavel", "Ответ"))
        self.assertEqual(self.repo.get_by_id(2), {"id": 2, "name": "pavel", "message": "Ответ"})

    def test_add_duplicate_id_raises(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.repo.add(1, "pavel", "Ответ")

    def test_add_wrong_type_raises(self):
        with self.assertRaises(TypeError):
            self.repo.add("2", "pavel", "Ответ")
        with self.assertRaises(TypeError):
            self.repo.add(2, None, "Ответ")

    def test_add_length_limits(self):
        self.assertTrue(self.repo.add(2, "n" * 256, "m" * 8096))
        with self.assertRaises(ValueError):
            self.repo.add(3, "n" * 257, "Ответ")
        with self.assertRaises(ValueError):
            self.repo.add(4, "pavel", "m" * 8097)

    def test_get_by_id_found(self):
        self.assertEqual(self.repo.get_by_id(1), {"id": 1, "name": "liza_vas", "message": "<p>Привет</p>"})

    def test_get_by_id_not_found(self):
        self.assertIsNone(self.repo.get_by_id(404))

    def test_get_by_name_found(self):
        self.repo.add(2, "pavel", "Ответ")
        self.repo.add(3, "liza_vas", "Спасибо")
        self.assertEqual([row["id"] for row in self.repo.get_by_name("liza_vas")], [1, 3])

    def test_get_by_name_not_found(self):
        self.assertEqual(self.repo.get_by_name("nobody"), [])

    def test_update_success(self):
        self.assertTrue(self.repo.update(1, "Изменено"))
        self.assertEqual(self.repo.get_by_id(1)["message"], "Изменено")

    def test_update_not_existing_id(self):
        self.assertFalse(self.repo.update(404, "Изменено"))

    def test_update_wrong_message_raises(self):
        with self.assertRaises(ValueError):
            self.repo.update(1, "m" * 8097)
        with self.assertRaises(TypeError):
            self.repo.update(1, 123)

    def test_delete_success(self):
        self.assertTrue(self.repo.delete(1))
        self.assertIsNone(self.repo.get_by_id(1))

    def test_delete_not_existing_id(self):
        self.assertFalse(self.repo.delete(404))
        self.assertIsNotNone(self.repo.get_by_id(1))


if __name__ == "__main__":
    unittest.main()
