import unittest  # Подключаем unittest, встроенную библиотеку Python для запуска проверок.
from unittest.mock import patch  # Берём patch, который временно заменяет функцию на время проверки.

from src import my_project  # Подключаем весь файл программы, чтобы узнать его расположение.
from src.my_project import skryt_parol, registratsiya  # Берём две нужные функции, маскировку пароля и регистрацию.

VERNYI_LOGIN = "student_1"  # Запоминаем допустимый логин для повторного использования.
VERNYI_PAROL = "Пароль1!"  # Задаём учебный пароль со всеми нужными символами.
PUT_K_PROGRAMME = my_project.__file__  # __file__ даёт путь к настоящему файлу программы.


def zapustit_programmu():  # Объявляем помощника для проверки прямого запуска.
    """Запускает файл my_project.py целиком, как будто его запустили из терминала."""  # Описываем, зачем запускаем файл отдельно от обычного импорта.
    import runpy  # Берём встроенное средство Python для запуска файла по пути.
    with patch("logging.FileHandler"):  # Временно подменяем запись в файл журнала, чтобы тест не держал файл открытым.
        runpy.run_path(PUT_K_PROGRAMME, run_name="__main__")  # Запускаем программу как основной файл. run_path сам задаёт __file__ для вычисления пути.


class TestRegistraciya(unittest.TestCase):  # Класс объединяет проверки регистрации. TestCase даёт команды для сравнения ответов.
    """Проверка всей цепочки регистрации: логин -> пароль -> подтверждение -> лог."""  # Напоминаем порядок действий от проверки логина до журнала.

    def zaregistrirovat(self, login, parol, povtor):  # Вспомогательный метод принимает три входных значения для одного примера.
        with self.assertLogs(level="DEBUG") as zapisi:  # assertLogs собирает сообщения журнала от уровня DEBUG и выше в zapisi.
            rezultat = registratsiya(login, parol, povtor)  # Передаём значения настоящей функции регистрации.
        return rezultat, "\n".join(zapisi.output)  # Возвращаем ответ и объединённые через перенос строки сообщения журнала.

    def test_uspeshnaya_registraciya_s_obychnym_loginom(self):  # Проверяем успешную регистрацию с обычным именем.
        rezultat, zhurnal = self.zaregistrirovat(VERNYI_LOGIN, VERNYI_PAROL, VERNYI_PAROL)  # Передаём правильный логин и два одинаковых пароля, получаем ответ и журнал.
        self.assertEqual(rezultat, (True, ""))  # assertEqual сравнивает ответ с парой из успеха и пустой строки.
        self.assertIn(skryt_parol(VERNYI_PAROL), zhurnal)  # assertIn требует, чтобы в журнале присутствовали числовые коды пароля.
        self.assertNotIn(VERNYI_PAROL, zhurnal)  # assertNotIn проверяет, что самого пароля открытым текстом там нет.

    def test_uspeshnaya_registraciya_s_loginom_telefonom(self):  # Проверяем телефон в качестве логина.
        rezultat, _ = self.zaregistrirovat("+7-913-123-4567", VERNYI_PAROL, VERNYI_PAROL)  # Передаём телефон с дефисами. Знак _ означает, что журнал здесь не понадобится.
        self.assertEqual(rezultat, (True, ""))  # Ожидаем успех без сообщения об ошибке.

    def test_uspeshnaya_registraciya_s_loginom_email(self):  # Проверяем почту в качестве логина.
        rezultat, _ = self.zaregistrirovat("liza.v@mail.ru", VERNYI_PAROL, VERNYI_PAROL)  # Указываем адрес с @ и точкой перед ru.
        self.assertEqual(rezultat, (True, ""))  # Ожидаем успешную регистрацию.

    def test_pustoy_login_vydaet_oshibku(self):  # Проверяем пустой логин.
        rezultat, _ = self.zaregistrirovat("", VERNYI_PAROL, VERNYI_PAROL)  # Оставляем первое поле пустым при правильном пароле.
        self.assertEqual(rezultat, (False, "Логин не может быть пустым"))  # Ожидаем отказ именно из-за отсутствия логина.

    def test_login_iz_chernogo_spiska_vydaet_oshibku(self):  # Проверяем запрет на служебные имена.
        rezultat, _ = self.zaregistrirovat("ROOT", VERNYI_PAROL, VERNYI_PAROL)  # Вводим ROOT большими буквами, чтобы проверить приведение к маленьким.
        self.assertEqual(rezultat, (False, "Логин находится в черном списке"))  # Ждём сообщение о запрете имени.

    def test_korotkiy_login_vydaet_oshibku(self):  # Проверяем слишком короткий логин.
        rezultat, _ = self.zaregistrirovat("liza", VERNYI_PAROL, VERNYI_PAROL)  # Передаём четыре буквы вместо необходимых пяти.
        self.assertEqual(rezultat, (False, "Логин должен содержать минимум 5 символов"))  # Сверяем отказ с правилом о минимальной длине.

    def test_login_na_kirillice_vydaet_oshibku(self):  # Проверяем имя из русских букв.
        rezultat, _ = self.zaregistrirovat("студент", VERNYI_PAROL, VERNYI_PAROL)  # Подставляем кириллицу в поле логина.
        self.assertEqual(rezultat[0], False)  # Первый элемент ответа, с номером 0, должен означать отказ.
        self.assertIn("только латинские буквы", rezultat[1])  # Во втором элементе, с номером 1, ищем пояснение про латинские буквы.

    def test_pustoy_parol_vydaet_oshibku(self):  # Проверяем отсутствие пароля.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, "", "")  # Передаём две пустые строки вместо пароля и повтора.
        self.assertEqual(rezultat, (False, "Пароль не может быть пустым"))  # Ожидаем точную причину отказа.

    def test_korotkiy_parol_vydaet_oshibku(self):  # Проверяем слишком короткий пароль.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, "Па1!ль", "Па1!ль")  # Вводим шесть символов вместо семи и повторяем их.
        self.assertEqual(rezultat, (False, "Пароль должен содержать минимум 7 символов"))  # Сверяем сообщение о длине пароля.

    def test_parol_na_latinice_vydaet_oshibku(self):  # Проверяем латинские буквы в пароле.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, "Password1!", "Password1!")  # Передаём одинаковые пароли с английским словом.
        self.assertEqual(rezultat[0], False)  # Проверяем, что регистрация отклонена.
        self.assertIn("только кириллицу", rezultat[1])  # Ищем в объяснении упоминание кириллицы.

    def test_parol_bez_zaglavnoy_bukvy_vydaet_oshibku(self):  # Проверяем обязательную большую букву.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, "пароль1!", "пароль1!")  # Передаём пароль только с маленькими буквами, цифрой и знаком.
        self.assertEqual(rezultat, (False, "Пароль должен содержать заглавную букву"))  # Ждём требование добавить заглавную букву.

    def test_parol_bez_strochnoy_bukvy_vydaet_oshibku(self):  # Проверяем обязательную маленькую букву.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, "ПАРОЛЬ1!", "ПАРОЛЬ1!")  # Передаём пароль, все буквы которого большие.
        self.assertEqual(rezultat, (False, "Пароль должен содержать строчную букву"))  # Ждём требование добавить строчную букву.

    def test_parol_bez_cifry_vydaet_oshibku(self):  # Проверяем обязательную цифру.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, "Пароль!!", "Пароль!!")  # Вместо цифры ставим второй восклицательный знак.
        self.assertEqual(rezultat, (False, "Пароль должен содержать цифру"))  # Сверяем отказ из-за отсутствия цифры.

    def test_parol_bez_specsimvola_vydaet_oshibku(self):  # Проверяем обязательный специальный знак.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, "Пароль12", "Пароль12")  # Берём только буквы и цифры.
        self.assertEqual(rezultat, (False, "Пароль должен содержать специальный символ"))  # Ждём просьбу добавить специальный знак.

    def test_parol_i_podtverzhdenie_ne_sovpadayut(self):  # Проверяем несовпадающий повтор.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, VERNYI_PAROL, "Пароль2!")  # Во втором вводе меняем цифру 1 на 2.
        self.assertEqual(rezultat, (False, "Пароль и подтверждение пароля не совпадают"))  # Сравниваем ответ с отказом из-за несовпадения.

    # БАГ 1 (найден и ИСПРАВЛЕН) — src/my_project.py, функция skryt_parol:
    # раньше skryt_parol(None) падала с TypeError до блока try.
    # Исправлено: добавлено "if parol is None: return ''" и str(parol).
    def test_vse_znacheniya_none_ne_lomayut_programmu(self):  # Проверяем обработку трёх отсутствующих значений.
        rezultat, _ = self.zaregistrirovat(None, None, None)  # Вместо строк передаём None во все три поля.
        self.assertEqual(rezultat, (False, "Логин не может быть пустым"))  # Ожидаем понятный отказ по первому полю.

    # БАГ 2 (найден и ИСПРАВЛЕН) — src/my_project.py, функция registratsiya, блок except:
    # логин-число вызывал AttributeError (.lower()), который не перехватывался.
    # Исправлено: except (ValueError, TypeError, AttributeError, re.error)
    def test_login_chislo_obrabatyvaetsya_bez_padeniya(self):  # Проверяем число вместо текстового логина.
        rezultat, _ = self.zaregistrirovat(12345, VERNYI_PAROL, VERNYI_PAROL)  # Вводим число 12345 без кавычек, поэтому у него нет метода lower.
        self.assertEqual(rezultat, (False, "Ошибка выполнения программы"))  # Проверяем, что программа перехватила ошибку и вернула отказ.

    def test_parol_chislo_obrabatyvaetsya_bez_padeniya(self):  # Проверяем число вместо строки пароля.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, 1234567, 1234567)  # Передаём число в оба поля пароля. len не умеет считать длину целого числа.
        self.assertEqual(rezultat, (False, "Ошибка выполнения программы"))  # Ждём обработанную ошибку вместо остановки программы.

    # --- Крайние (граничные) случаи ---
    def test_login_rovno_5_simvolov_prinimaetsya(self):  # Проверяем минимальную длину обычного логина.
        rezultat, _ = self.zaregistrirovat("liza5", VERNYI_PAROL, VERNYI_PAROL)  # Указываем ровно пять символов.
        self.assertEqual(rezultat, (True, ""))  # Граничная длина подходит, ожидаем успех.

    def test_parol_rovno_7_simvolov_prinimaetsya(self):  # Проверяем минимальную длину пароля.
        rezultat, _ = self.zaregistrirovat(VERNYI_LOGIN, "Пар1!ль", "Пар1!ль")  # Передаём ровно семь допустимых символов.
        self.assertEqual(rezultat, (True, ""))  # Ожидаем успех на самой границе.

    def test_telefon_v_nevernom_formate_vydaet_oshibku(self):  # Проверяем неверный формат телефона.
        rezultat, _ = self.zaregistrirovat("+79131234567", VERNYI_PAROL, VERNYI_PAROL)  # Убираем дефисы из телефонного номера.
        self.assertEqual(rezultat[0], False)  # Ожидаем отказ в первом элементе ответа.

    def test_email_bez_domennoy_zony_vydaet_oshibku(self):  # Проверяем неполный почтовый адрес.
        rezultat, _ = self.zaregistrirovat("liza@mail", VERNYI_PAROL, VERNYI_PAROL)  # После mail пропускаем точку и окончание, например ru.
        self.assertEqual(rezultat[0], False)  # Ожидаем отказ для такого адреса.

    def test_login_proveryaetsya_ranshe_parolya(self):  # Проверяем приоритет проверки логина.
        rezultat, _ = self.zaregistrirovat("admin", "", "")  # Одновременно указываем запрещённый логин и пустой пароль.
        self.assertEqual(rezultat, (False, "Логин находится в черном списке"))  # Ожидаем первую причину отказа, то есть запрещённое имя.


class TestMaskirovkaIZapuskProgrammy(unittest.TestCase):  # Вторая группа тестов проверяет маскировку и работу через консоль.
    """Проверка маскировки пароля и запуска программы целиком."""  # Краткое описание этой группы.

    def test_maskirovka_parolya_v_kody_simvolov(self):  # Проверяем перевод каждого символа в его числовой код.
        self.assertEqual(skryt_parol("Ab1"), "65-98-49")  # Коды A, b и 1 равны 65, 98 и 49. Ожидаем дефисы между ними.

    def test_zapusk_vsey_programmy_vyvodit_rezultat(self):  # Проверяем вывод всей программы при успехе.
        otvety = [VERNYI_LOGIN, VERNYI_PAROL, VERNYI_PAROL]  # Готовим три правильных ответа вместо ввода вручную.
        with (  # Объединяем временные подмены на время запуска.
            patch("builtins.input", side_effect=otvety),  # side_effect выдаёт ответы по одному на каждый вызов input.
            patch("builtins.print") as pechat,  # Заменяем print объектом, который запомнит всё напечатанное.
            self.assertLogs(level="DEBUG"),  # Перехватываем журнал событий запуска.
        ):  # Все временные замены действуют внутри этого блока.
            zapustit_programmu()  # Запускаем файл с заранее подготовленными ответами.
        pechat.assert_any_call("Результат:", True)  # assert_any_call ищет среди всех вызовов печати вывод результата True.
        pechat.assert_any_call("Сообщение:", "")  # Проверяем, что текст причины отказа пуст.

    def test_zapusk_programmy_s_nevernym_loginom_vyvodit_false(self):  # Проверяем вывод программы для запрещённого имени.
        otvety = ["admin", VERNYI_PAROL, VERNYI_PAROL]  # Готовим логин admin и два правильных пароля.
        with (  # Начинаем блок временных замен.
            patch("builtins.input", side_effect=otvety),  # Вместо клавиатуры по очереди передаём три готовых строки.
            patch("builtins.print") as pechat,  # Сохраняем вызовы print для последующей проверки.
            self.assertLogs(level="DEBUG"),  # Перехватываем журнал событий запуска.
        ):  # Все временные замены действуют внутри этого блока.
            zapustit_programmu()  # Запускаем программу с запрещённым именем.
        pechat.assert_any_call("Результат:", False)  # Проверяем, что пользователю вывели False, то есть отказ.
        pechat.assert_any_call("Сообщение:", "Логин находится в черном списке")  # Проверяем, что напечатана точная причина отказа.


if __name__ == "__main__":  # Если файл запустили напрямую, выполняем следующую строку.
    unittest.main()  # unittest находит и запускает тесты в этом файле.
