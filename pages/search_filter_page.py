from selenium.webdriver.common.by import By  # By задаёт способ поиска элемента, например по его уникальному номеру или имени.
from selenium.webdriver.support import expected_conditions as usloviya  # Под именем usloviya загружаем готовые условия ожидания для браузера.
from selenium.webdriver.support.ui import Select, WebDriverWait  # Select работает с выпадающим списком, WebDriverWait ждёт выполнения условия.


class StranitsaFiltrov:  # Класс описывает одну страницу. Тесты обращаются к ней через понятные действия.
    ADRES = "https://www.globalsqa.com/angularJs-protractor/SearchFilter/"  # Адрес учебной страницы с таблицей операций.

    _POLE_POLUCHATELYA = (By.ID, "input1")  # Находим поле получателя по его идентификатору input1 в разметке сайта.
    _SPISOK_SCHETOV = (By.ID, "input2")  # По имени input2 находим список счетов.
    _SPISOK_VIDOV = (By.ID, "input3")  # По имени input3 находим список видов операций.
    _POLE_RASKHODOV = (By.ID, "input4")  # Поле input4 ищет получателя среди расходов.
    _STROKI = (By.CSS_SELECTOR, "table tbody tr")  # Путь CSS указывает на строки tr внутри тела tbody таблицы table.

    def __init__(self, brauzer):  # При создании объекта страницы получаем средство управления Chrome.
        self._brauzer = brauzer  # Сохраняем его в объекте. Начальный знак подчёркивания отмечает внутреннее поле.

    def otkryt(self):  # Объявляем действие открытия страницы.
        self._brauzer.get(self.ADRES)  # get загружает сайт по сохранённому адресу.
        WebDriverWait(self._brauzer, 10).until(usloviya.presence_of_all_elements_located(self._STROKI))  # Ждём до 10 секунд, пока в разметке появится хотя бы одна строка таблицы.
        return self  # Возвращаем сам объект страницы, чтобы тест сразу мог с ним работать.

    def _vvesti(self, orientir, tekst):  # Общий способ ввести текст в любое из двух полей.
        pole = self._brauzer.find_element(*orientir)  # Звёздочка раскрывает пару из способа поиска и значения. Находим одно поле.
        pole.clear()  # Стираем старое содержимое поля.
        pole.send_keys(tekst)  # Передаём текст так, будто его набрали с клавиатуры.

    def iskat_poluchatelya(self, tekst):  # Объявляем поиск по получателю платежа.
        self._vvesti(self._POLE_POLUCHATELYA, tekst)  # Вводим запрос в первое поле.

    def iskat_v_raskhodakh(self, tekst):  # Объявляем поиск получателя среди расходов.
        self._vvesti(self._POLE_RASKHODOV, tekst)  # Вводим запрос в четвёртое поле.

    def vybrat_schet(self, schet):  # Метод принимает видимое название счёта.
        Select(self._brauzer.find_element(*self._SPISOK_SCHETOV)).select_by_visible_text(schet)  # Находим список счетов и выбираем пункт по его надписи.

    def vybrat_vid(self, vid):  # Метод принимает вид операции, например доход.
        Select(self._brauzer.find_element(*self._SPISOK_VIDOV)).select_by_visible_text(vid)  # Находим список видов и выбираем пункт с указанной надписью.

    def sbrosit_filtry(self):  # Объявляем действие для возврата к исходным настройкам.
        self._vvesti(self._POLE_POLUCHATELYA, "")  # Очищаем поиск по получателю с помощью пустой строки.
        self._vvesti(self._POLE_RASKHODOV, "")  # Так же очищаем поиск по расходам.
        self.vybrat_schet("All Accounts")  # Выбираем «Все счета».
        self.vybrat_vid("All Types")  # Выбираем «Все виды операций».

    def prochitat_stroki(self):  # Метод считывает строки таблицы после применения фильтров.
        stroki = []  # Готовим пустой список для найденных операций.
        for stroka in self._brauzer.find_elements(*self._STROKI):  # Перебираем все строки тела таблицы, которые браузер нашёл сейчас.
            yacheiki = [yacheika.text for yacheika in stroka.find_elements(By.TAG_NAME, "td")]  # Собираем текст ячеек td этой строки в порядке слева направо.
            stroki.append({"account": yacheiki[1], "type": yacheiki[2], "payee": yacheiki[3], "amount": int(yacheiki[4])})  # Пропускаем ячейку 0. Запоминаем счёт, вид, получателя и сумму как целое число.
        return stroki  # Возвращаем список операций. Если совпадений нет, он пуст.

    def poluchateli(self):  # Метод получает только имена получателей платежей.
        return [stroka["payee"] for stroka in self.prochitat_stroki()]  # Из каждой записи берём значение payee, сохраняя порядок и повторы.
