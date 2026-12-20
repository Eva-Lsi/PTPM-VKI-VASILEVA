import sqlite3  # Подключаем SQLite, чтобы проверить конкретную ошибку при совпадении номеров.
import unittest  # Подключаем unittest, встроенную библиотеку Python для запуска проверок.

from src.database import DatabaseRepository  # Берём из файла database.py класс для работы с таблицей.


class TestBazy(unittest.TestCase):  # Объединяем проверки пяти операций с базой.

    def setUp(self):  # setUp автоматически готовит отдельные данные перед каждым тестом.
        self.baza = DatabaseRepository(":memory:")  # Открываем настоящую базу в оперативной памяти без файла на диске.
        self.baza.add(1, "liza_vas", "<p>Привет</p>")  # Заранее кладём одну запись с номером 1. В этом файле данные задаём вручную.

    def tearDown(self):  # tearDown выполняется после каждого теста.
        self.baza.soedinenie.close()  # Закрываем соединение. Содержимое временной базы исчезает.

    def test_dobavlenie(self):  # Проверяем успешное добавление.
        self.assertTrue(self.baza.add(2, "pavel", "Ответ"))  # Добавляем запись 2 и требуем, чтобы add вернул True.
        self.assertEqual(self.baza.get_by_id(2), {"id": 2, "name": "pavel", "message": "Ответ"})  # Читаем запись и сверяем все три поля с ожидаемыми.

    def test_povtornyi_nomer_zapreshchen(self):  # Проверяем запрет на повторный номер.
        with self.assertRaises(sqlite3.IntegrityError):  # Ожидаем IntegrityError, то есть нарушение правила уникальности.
            self.baza.add(1, "pavel", "Ответ")  # Пытаемся занять номер 1, который уже использован в setUp.

    def test_naideno_po_nomeru(self):  # Проверяем поиск по существующему номеру.
        self.assertEqual(self.baza.get_by_id(1), {"id": 1, "name": "liza_vas", "message": "<p>Привет</p>"})  # Сравниваем найденную запись со всеми исходными данными из setUp.

    def test_nomer_ne_naiden(self):  # Проверяем поиск отсутствующего номера.
        self.assertIsNone(self.baza.get_by_id(404))  # assertIsNone требует, чтобы для номера 404 вернулось None.

    def test_naideno_po_imeni(self):  # Проверяем отбор нескольких комментариев одного автора.
        self.baza.add(2, "pavel", "Ответ")  # Добавляем чужую запись, которая не должна попасть в результат.
        self.baza.add(3, "liza_vas", "Спасибо")  # Добавляем ещё один комментарий первого автора.
        self.assertEqual([stroka["id"] for stroka in self.baza.get_by_name("liza_vas")], [1, 3])  # Берём только номера найденных записей и ждём 1 и 3 именно в таком порядке.

    def test_net_avtora(self):  # Проверяем поиск неизвестного автора.
        self.assertEqual(self.baza.get_by_name("nobody"), [])  # Ожидаем пустой список, потому что у этого имени нет записей.

    def test_izmenenie(self):  # Проверяем успешную замену текста.
        self.assertTrue(self.baza.update(1, "Изменено"))  # Меняем текст у номера 1 и ожидаем True.
        self.assertEqual(self.baza.get_by_id(1)["message"], "Изменено")  # Снова читаем запись, чтобы проверить, что замена сохранилась.

    def test_nechego_menyat(self):  # Проверяем попытку изменить отсутствующую запись.
        self.assertFalse(self.baza.update(404, "Изменено"))  # Для номера 404 ожидаем False, так как изменять нечего.

    def test_udalenie(self):  # Проверяем удаление существующей записи.
        self.assertTrue(self.baza.delete(1))  # Удаляем номер 1 и ожидаем подтверждение True.
        self.assertIsNone(self.baza.get_by_id(1))  # Повторный поиск не должен найти удалённую запись.

    def test_nechego_udalyat(self):  # Проверяем попытку удалить отсутствующую запись.
        self.assertFalse(self.baza.delete(404))  # Ожидаем False при удалении номера 404.
        self.assertIsNotNone(self.baza.get_by_id(1))  # Дополнительно убеждаемся, что первая запись осталась на месте.


if __name__ == "__main__":  # Если файл запустили напрямую, выполняем следующую строку.
    unittest.main()  # unittest находит и запускает тесты в этом файле.
