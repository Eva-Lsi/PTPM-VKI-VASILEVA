from tempfile import TemporaryDirectory  # Берём средство создания временной папки для отдельной базы каждого теста.
import unittest  # Подключаем unittest, встроенную библиотеку Python для запуска проверок.
from unittest.mock import Mock, patch  # Mock создаёт объект-замену, patch временно подменяет конкретную функцию.

from src.console import VvodSKlaviatury, VvodDannykh  # Берём класс ввода с клавиатуры и его общий шаблон.
from src.controller import Controller  # Подключаем контроллер, который связывает части программы.
from src.notifier import PochtovyiUvedomitel, Uvedomitel  # Берём имитацию почты и общий шаблон уведомителя.
from src.storage import Khranilishche  # Подключаем настоящее хранилище SQLite.
from src.validator import ProverkaRegistratsii  # Подключаем настоящую проверку регистрации.

PUT_K_BAZE = "test_registration.db"  # Задаём имя файла внутри временной папки.
PAROL = "Пароль1!"  # Одно учебное значение пароля для нескольких проверок.


class TestSovmestnoiRaboty(unittest.TestCase):  # Три интеграционных теста проверяют совместную работу контроллера, правил и SQLite.

    def setUp(self):  # unittest автоматически вызывает setUp перед каждым тестом.
        papka = TemporaryDirectory()  # Создаём отдельную пустую папку. Чужие файлы тест не удаляет.
        self.addCleanup(papka.cleanup)  # addCleanup запоминает, что после проверки временную папку нужно убрать.
        self.khranilishche = Khranilishche(f"{papka.name}/{PUT_K_BAZE}")  # Открываем настоящую базу в новой папке и создаём таблицу.
        self.vvod = Mock(spec=VvodDannykh)  # Заменяем клавиатуру. spec разрешает обращаться только к именам из шаблона ввода.
        self.uvedomitel = Mock(spec=Uvedomitel)  # Заменяем отправителя. Подмена запомнит, с каким текстом её вызвали.
        self.kontroller = Controller(ProverkaRegistratsii(), self.khranilishche, self.vvod, self.uvedomitel)  # Собираем контроллер из двух настоящих частей и двух замен.

    def tearDown(self):  # После каждого теста unittest вызывает tearDown.
        self.khranilishche.baza.close()  # Закрываем соединение до удаления временной папки.

    def test_vernye_dannye_zapisany_i_otpravleny(self):  # Проверяем весь путь правильных данных от ввода до записи и уведомления.
        for login in ["liza_vas", "+7-913-000-1122", "liza@nsu.ru"]:  # По очереди пробуем обычное имя, телефон и почту.
            with self.subTest(login=login):  # subTest показывает в отчёте, для какого логина произошёл сбой.
                self.vvod.sprosit.return_value = (login, PAROL, PAROL)  # return_value задаёт три ответа, которые замена вернёт вместо ввода вручную.

                rezultat = self.kontroller.zapustit()  # Запускаем одну регистрацию через контроллер.

                self.assertEqual(rezultat, (True, ""))  # assertEqual сравнивает фактический ответ с ожидаемым успехом без ошибки.
                self.assertEqual(self.khranilishche.naiti(login, PAROL, PAROL), (True, ""))  # Читаем настоящую базу и проверяем, что успех действительно сохранён.
                self.uvedomitel.otpravit.assert_called_with(f"{login}: успешно")  # Проверяем текст последнего вызова отправителя для этого логина.

    def test_otvet_iz_bazy(self):  # Проверяем, что готовая запись важнее новой проверки.
        self.khranilishche.dobavit("liza_vas", PAROL, PAROL, False, "Ошибка из базы")  # Специально сохраняем отказ для правильных данных. При новом расчёте был бы успех.
        self.vvod.sprosit.return_value = ("liza_vas", PAROL, PAROL)  # Настраиваем ввод той же тройки, что уже есть в базе.

        rezultat = self.kontroller.zapustit()  # Запускаем контроллер, который должен найти запись.

        self.assertEqual(rezultat, (False, "Ошибка из базы"))  # Ждём именно придуманную ошибку, чтобы отличить чтение от новой проверки.
        self.uvedomitel.otpravit.assert_called_once_with("liza_vas: Ошибка из базы")  # Проверяем, что отправителя вызвали ровно один раз с этой ошибкой.

    def test_oshibka_zapisana_i_otpravlena(self):  # Проверяем совместную работу при отказе в регистрации.
        primery = [  # Составляем список пар из входных данных и ожидаемой причины отказа.
            (("", PAROL, PAROL), "Логин не может быть пустым"),  # Вместо логина передаём пустую строку.
            (("root", PAROL, PAROL), "Логин находится в черном списке"),  # Пробуем запрещённый логин root.
            (("liz", PAROL, PAROL), "Логин должен содержать минимум 5 символов"),  # В имени всего три символа вместо пяти.
            (("лиза_вас", PAROL, PAROL), "Логин может содержать только латинские буквы, цифры и знак подчеркивания"),  # В обычном логине используем русские буквы вместо латинских.
            (("liza_vas", "", ""), "Пароль не может быть пустым"),  # Оставляем пароль и повтор пустыми.
            (("liza_vas", "Па1!", "Па1!"), "Пароль должен содержать минимум 7 символов"),  # Указываем пароль из четырёх символов вместо семи.
            (("liza_vas", "Parol1!", "Parol1!"), "Пароль может содержать только кириллицу, цифры и специальные символы"),  # Вставляем латинские буквы в пароль.
            (("liza_vas", "пароль1!", "пароль1!"), "Пароль должен содержать заглавную букву"),  # Пропускаем большую русскую букву.
            (("liza_vas", "ПАРОЛЬ1!", "ПАРОЛЬ1!"), "Пароль должен содержать строчную букву"),  # Пропускаем маленькую русскую букву.
            (("liza_vas", "Пароль!!", "Пароль!!"), "Пароль должен содержать цифру"),  # Составляем пароль без цифры.
            (("liza_vas", "Пароль11", "Пароль11"), "Пароль должен содержать специальный символ"),  # Составляем пароль без специального знака.
            (("liza_vas", PAROL, "Пароль2!"), "Пароль и подтверждение пароля не совпадают"),  # Меняем одну цифру в повторе пароля.
        ]  # Заканчиваем список из двенадцати примеров.
        for dannye, oshibka in primery:  # Разбираем каждый пример на три входных значения и ожидаемый текст.
            with self.subTest(dannye=dannye):  # Выделяем пример в отдельную проверку внутри теста.
                self.vvod.sprosit.return_value = dannye  # Передаём тройку через замену клавиатуры.

                rezultat = self.kontroller.zapustit()  # Запускаем регистрацию для текущего примера.

                self.assertEqual(rezultat, (False, oshibka))  # Сравниваем отказ и причину с ожидаемой парой.
                self.assertEqual(self.khranilishche.naiti(*dannye), (False, oshibka))  # Звёздочка передаёт три значения отдельно. Сверяем запись в SQLite.
                self.uvedomitel.otpravit.assert_called_with(f"{dannye[0]}: {oshibka}")  # Проверяем текст уведомления. Элемент с номером 0 содержит логин.


class TestOtdelnykhChastei(unittest.TestCase):  # Здесь проверяем отдельные части без запуска общего контроллера.

    def test_dobavit_naiti_udalit(self):  # Проверяем добавление, чтение и удаление в настоящей SQLite.
        khranilishche = Khranilishche(":memory:")  # Создаём базу в оперативной памяти. Файла на диске не будет.
        self.addCleanup(khranilishche.baza.close)  # Планируем закрытие базы даже при падении проверки. Скобок у close здесь нет.

        khranilishche.dobavit("liza_vas", PAROL, PAROL, True, "")  # Добавляем запись об успешной регистрации.
        self.assertEqual(khranilishche.naiti("liza_vas", PAROL, PAROL), (True, ""))  # Читаем запись по трём полям и сверяем результат.

        khranilishche.udalit("liza_vas", PAROL, PAROL)  # Удаляем эту же запись по её ключу.
        self.assertIsNone(khranilishche.naiti("liza_vas", PAROL, PAROL))  # assertIsNone требует, чтобы поиск больше не находил запись.

    def test_vvod_i_pechat_pisma(self):  # Проверяем консоль и имитацию письма отдельно от базы и контроллера.
        with patch("builtins.input", side_effect=["liza_vas", PAROL, PAROL]):  # Временно подменяем input. side_effect выдаёт три ответа по очереди.
            dannye = VvodSKlaviatury().sprosit()  # Вызываем реальный метод ввода и собираем ответы.
        with patch("builtins.print") as podmena_pechati:  # Временно заменяем print и запоминаем вызовы печати.
            PochtovyiUvedomitel().otpravit("liza_vas: успешно")  # Просим имитацию почты показать сообщение.

        self.assertEqual(dannye, ("liza_vas", PAROL, PAROL))  # Сравниваем полученные данные с заданными, включая порядок.
        podmena_pechati.assert_called_once_with("Письмо на сервер отправлено: liza_vas: успешно")  # Проверяем, что напечатана ровно одна строка с ожидаемым текстом.
        self.assertIsNone(VvodDannykh.sprosit(VvodSKlaviatury()))  # Вызываем пустой метод шаблона ввода напрямую и ожидаем None.
        self.assertIsNone(Uvedomitel.otpravit(PochtovyiUvedomitel(), ""))  # Так же проверяем пустой метод шаблона отправки.


if __name__ == "__main__":  # Если файл запустили напрямую, выполняем следующую строку.
    unittest.main()  # unittest находит и запускает тесты в этом файле.
