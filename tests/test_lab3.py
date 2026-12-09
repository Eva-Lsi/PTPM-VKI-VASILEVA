import os
import unittest
from unittest.mock import Mock, patch

from src.console import ConsoleInterface, UserInterface
from src.controller import Controller
from src.notifier import MailNotifier, Notifier
from src.storage import RegistrationStorage
from src.validator import RegistrationValidator

DB_PATH = "test_registration.db"
PASSWORD = "Пароль1!"


class TestControllerIntegration(unittest.TestCase):

    def setUp(self):
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)
        self.storage = RegistrationStorage(DB_PATH)
        self.ui = Mock(spec=UserInterface)
        self.notifier = Mock(spec=Notifier)
        self.controller = Controller(RegistrationValidator(), self.storage, self.ui, self.notifier)

    def tearDown(self):
        self.storage.db.close()

    def test_correct_data_saved_and_sent(self):
        for login in ["liza_vas", "+7-913-000-1122", "liza@nsu.ru"]:
            with self.subTest(login=login):
                self.ui.ask.return_value = (login, PASSWORD, PASSWORD)

                result = self.controller.run()

                self.assertEqual(result, (True, ""))
                self.assertEqual(self.storage.select(login, PASSWORD, PASSWORD), (True, ""))
                self.notifier.send.assert_called_with(f"{login}: успешно")

    def test_result_taken_from_db(self):
        self.storage.insert("liza_vas", PASSWORD, PASSWORD, False, "Ошибка из базы")
        self.ui.ask.return_value = ("liza_vas", PASSWORD, PASSWORD)

        result = self.controller.run()

        self.assertEqual(result, (False, "Ошибка из базы"))
        self.notifier.send.assert_called_once_with("liza_vas: Ошибка из базы")

    def test_wrong_data_saved_with_error(self):
        cases = [
            (("", PASSWORD, PASSWORD), "Логин не может быть пустым"),
            (("root", PASSWORD, PASSWORD), "Логин находится в черном списке"),
            (("liz", PASSWORD, PASSWORD), "Логин должен содержать минимум 5 символов"),
            (("лиза_вас", PASSWORD, PASSWORD), "Логин может содержать только латинские буквы, цифры и знак подчеркивания"),
            (("liza_vas", "", ""), "Пароль не может быть пустым"),
            (("liza_vas", "Па1!", "Па1!"), "Пароль должен содержать минимум 7 символов"),
            (("liza_vas", "Parol1!", "Parol1!"), "Пароль может содержать только кириллицу, цифры и специальные символы"),
            (("liza_vas", "пароль1!", "пароль1!"), "Пароль должен содержать заглавную букву"),
            (("liza_vas", "ПАРОЛЬ1!", "ПАРОЛЬ1!"), "Пароль должен содержать строчную букву"),
            (("liza_vas", "Пароль!!", "Пароль!!"), "Пароль должен содержать цифру"),
            (("liza_vas", "Пароль11", "Пароль11"), "Пароль должен содержать специальный символ"),
            (("liza_vas", PASSWORD, "Пароль2!"), "Пароль и подтверждение пароля не совпадают"),
        ]
        for data, error in cases:
            with self.subTest(data=data):
                self.ui.ask.return_value = data

                result = self.controller.run()

                self.assertEqual(result, (False, error))
                self.assertEqual(self.storage.select(*data), (False, error))
                self.notifier.send.assert_called_with(f"{data[0]}: {error}")


class TestModules(unittest.TestCase):

    def test_storage_insert_select_remove(self):
        storage = RegistrationStorage(":memory:")
        self.addCleanup(storage.db.close)

        storage.insert("liza_vas", PASSWORD, PASSWORD, True, "")
        self.assertEqual(storage.select("liza_vas", PASSWORD, PASSWORD), (True, ""))

        storage.remove("liza_vas", PASSWORD, PASSWORD)
        self.assertIsNone(storage.select("liza_vas", PASSWORD, PASSWORD))

    def test_console_input_and_mail_sending(self):
        with patch("builtins.input", side_effect=["liza_vas", PASSWORD, PASSWORD]):
            data = ConsoleInterface().ask()
        with patch("builtins.print") as print_stub:
            MailNotifier().send("liza_vas: успешно")

        self.assertEqual(data, ("liza_vas", PASSWORD, PASSWORD))
        print_stub.assert_called_once_with("Письмо на сервер отправлено: liza_vas: успешно")
        self.assertIsNone(UserInterface.ask(ConsoleInterface()))
        self.assertIsNone(Notifier.send(MailNotifier(), ""))


if __name__ == "__main__":
    unittest.main()
