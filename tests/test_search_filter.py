import unittest  # Подключаем unittest, встроенную библиотеку Python для запуска проверок.

from selenium import webdriver  # Берём webdriver, с помощью которого Python управляет браузером.

from pages.search_filter_page import StranitsaFiltrov  # Подключаем класс со всеми действиями на странице фильтров.


class TestFiltrov(unittest.TestCase):  # Объединяем десять проверок сайта в класс на основе TestCase.

    def setUp(self):  # unittest вызывает этот метод перед каждым тестом.
        self.brauzer = webdriver.Chrome()  # Открываем отдельное окно Chrome для новой проверки.
        self.stranitsa = StranitsaFiltrov(self.brauzer).otkryt()  # Создаём объект страницы, открываем сайт и запоминаем страницу.

    def tearDown(self):  # unittest вызывает этот метод после каждой проверки.
        self.brauzer.quit()  # quit завершает работу запущенного тестом браузера.

    def test_bez_filtrov_vidny_vse_operatsii(self):  # Проверяем исходную таблицу без ограничений.
        self.assertEqual(  # assertEqual сравнит два списка с учётом порядка.
            self.stranitsa.poluchateli(),  # Считываем реальный список получателей со страницы.
            ["HouseRent", "InternetBill", "InternetBill", "Salary", "PowerBill"],  # Ожидаем пять записей. Счёт за интернет встречается дважды.
        )  # Заканчиваем сравнение исходной таблицы.

    def test_poisk_poluchatelya(self):  # Проверяем поиск по части названия получателя.
        self.stranitsa.iskat_poluchatelya("Internet")  # Вводим слово Internet в первое поле.
        self.assertEqual(self.stranitsa.poluchateli(), ["InternetBill", "InternetBill"])  # Проверяем, что остались ровно две оплаты интернета.

    def test_nalichnye(self):  # Проверяем отбор наличных операций.
        self.stranitsa.vybrat_schet("Cash")  # Выбираем Cash, то есть «Наличные».
        stroki = self.stranitsa.prochitat_stroki()  # Читаем оставшиеся операции.
        self.assertEqual(len(stroki), 3)  # len считает строки. Ожидаем ровно три.
        self.assertTrue(all(stroka["account"] == "Cash" for stroka in stroki))  # all требует, чтобы в каждой строке счёт был Cash.

    def test_sberegatelnyi_schet(self):  # Проверяем фильтр сберегательного счёта.
        self.stranitsa.vybrat_schet("Bank Savings")  # Выбираем Bank Savings, то есть «Сбережения в банке».
        self.assertEqual(self.stranitsa.poluchateli(), ["InternetBill", "Salary"])  # Ожидаем счёт за интернет и зарплату в указанном порядке.

    def test_dokhody(self):  # Проверяем фильтр доходов.
        self.stranitsa.vybrat_vid("INCOME")  # Выбираем INCOME, то есть «Доход».
        self.assertEqual(self.stranitsa.prochitat_stroki(), [  # Сравниваем все полученные строки со списком из одной операции.
            {"account": "Bank Savings", "type": "INCOME", "payee": "Salary", "amount": 5000}  # Ожидаем зарплату 5000 на сберегательный счёт.
        ])  # Закрываем список и сравнение доходов.

    def test_raskhody(self):  # Проверяем фильтр расходов.
        self.stranitsa.vybrat_vid("EXPENDITURE")  # Выбираем EXPENDITURE, то есть «Расход».
        stroki = self.stranitsa.prochitat_stroki()  # Считываем результат применения фильтра.
        self.assertEqual(len(stroki), 4)  # Проверяем, что осталось четыре операции.
        self.assertNotIn("Salary", [stroka["payee"] for stroka in stroki])  # assertNotIn проверяет, что зарплата отсутствует среди расходов.

    def test_poluchatel_raskhoda(self):  # Проверяем поиск по части названия расхода.
        self.stranitsa.iskat_v_raskhodakh("bill")  # Вводим bill маленькими буквами в поле расходов.
        self.assertEqual(self.stranitsa.poluchateli(), ["InternetBill", "InternetBill", "PowerBill"])  # Ждём два счёта за интернет и один за электричество.

    def test_tri_filtra_vmeste(self):  # Проверяем, как сразу три условия ограничивают выборку.
        self.stranitsa.vybrat_schet("Cash")  # Сначала оставляем операции за наличные.
        self.stranitsa.vybrat_vid("EXPENDITURE")  # Затем выбираем только расходы.
        self.stranitsa.iskat_poluchatelya("Internet")  # Добавляем поиск по слову Internet.
        self.assertEqual(self.stranitsa.prochitat_stroki(), [  # Сравниваем найденные операции с одним ожидаемым платежом.
            {"account": "Cash", "type": "EXPENDITURE", "payee": "InternetBill", "amount": 1200}  # Должна остаться оплата интернета наличными на сумму 1200.
        ])  # Заканчиваем сравнение всех полей единственной записи.

    def test_sbros_filtrov(self):  # Проверяем возврат полной таблицы после сброса.
        self.stranitsa.vybrat_schet("Bank Savings")  # Ограничиваем выборку сберегательным счётом.
        self.stranitsa.vybrat_vid("INCOME")  # Оставляем только доходы.
        self.stranitsa.iskat_poluchatelya("Sal")  # Ищем начало слова Salary, то есть «Зарплата».
        self.assertEqual(len(self.stranitsa.prochitat_stroki()), 1)  # Убеждаемся, что до сброса осталась одна операция.

        self.stranitsa.sbrosit_filtry()  # Очищаем оба поля и возвращаем списки в исходное состояние.
        self.assertEqual(len(self.stranitsa.prochitat_stroki()), 5)  # Проверяем, что снова видны все пять строк.

    def test_net_sovpadenii(self):  # Проверяем запрос без совпадений.
        self.stranitsa.iskat_poluchatelya("Nothing")  # Вводим слово Nothing, которого нет в названиях.
        self.assertEqual(self.stranitsa.prochitat_stroki(), [])  # Ожидаем пустой список операций.


if __name__ == "__main__":  # Если файл запустили напрямую, выполняем следующую строку.
    unittest.main()  # unittest находит и запускает тесты в этом файле.
