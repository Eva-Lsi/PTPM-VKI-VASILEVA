import os  # Берём инструменты для построения пути к файлу.
import unittest  # Подключаем unittest, встроенную библиотеку Python для запуска проверок.

from src.database import DatabaseRepository  # Берём настоящую SQLite через класс работы с базой.
from src.parser import ForumParser  # Подключаем класс разбора форума.

PUT_K_STRANITSE = os.path.join(os.path.dirname(__file__), "forum_page.html")  # __file__ указывает на этот тест. Рядом с ним находим сохранённую страницу форума.


class TestRazboraForuma(unittest.TestCase):  # Объединяем проверки чтения страницы в класс.

    def setUp(self):  # Перед каждой проверкой заново готовим исходную страницу.
        with open(PUT_K_STRANITSE, encoding="utf-8") as fail:  # Открываем файл в кодировке UTF-8. with закроет его при выходе из блока.
            self.html = fail.read()  # Читаем весь HTML из файла в строку. Интернет для этого не нужен.
        self.razbor = ForumParser()  # Создаём объект, который умеет находить сообщения.

    def test_nomera_i_imena(self):  # Проверяем извлечение номеров и авторов.
        kommentarii = self.razbor.razobrat_html(self.html)  # Разбираем сохранённую страницу на список записей.
        self.assertEqual(  # Начинаем сравнение двух списков.
            [(zapis["id"], zapis["name"]) for zapis in kommentarii],  # Собираем для каждой записи пару из номера и имени.
            [(200101, "liza_vas"), (200102, "mentor_pavel")],  # Ожидаем два конкретных номера с соответствующими авторами.
        )  # Завершаем сравнение, учитывая порядок сообщений.

    def test_razmetka_soobshcheniya(self):  # Проверяем, какие части разметки сохранились в сообщениях.
        kommentarii = self.razbor.razobrat_html(self.html)  # Получаем записи из того же файла.
        self.assertIn("<code>while True</code>", kommentarii[0]["message"])  # assertIn ищет фрагмент кода в первом сообщении. Нумерация начинается с нуля.
        self.assertNotIn("Отредактировано", kommentarii[0]["message"])  # assertNotIn проверяет, что пометка о правке исчезла.
        self.assertIn("<b>break</b>", kommentarii[1]["message"])  # Во втором сообщении должно сохраниться жирное выделение слова break.

    def test_iz_faila_v_bazu(self):  # Соединяем разбор файла и запись в SQLite в одном тесте.
        baza = DatabaseRepository(":memory:")  # Открываем пустую базу в памяти.
        self.addCleanup(baza.soedinenie.close)  # После теста автоматически закрываем соединение.
        baza.add(200101, "liza_vas", "Старый текст")  # Один номер уже есть, его нужно обновить.
        zapisi = self.razbor.razobrat_html(self.html)  # Получаем две записи из forum_page.html.
        skolko = self.razbor.save_to_db(zapisi, baza)  # Передаём обе записи на сохранение.
        self.assertEqual(skolko, 2)  # Считаем и обновление, и добавление.
        self.assertEqual(baza.get_by_id(200101), zapisi[0])  # Старая запись теперь совпадает с первой из файла.
        self.assertEqual(baza.get_by_id(200102), zapisi[1])  # Вторая запись появилась целиком.

if __name__ == "__main__":  # Если файл запустили напрямую, выполняем следующую строку.
    unittest.main()  # unittest находит и запускает тесты в этом файле.
