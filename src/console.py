from abc import ABC, abstractmethod


class UserInterface(ABC):
    @abstractmethod
    def ask(self):
        pass


class ConsoleInterface(UserInterface):
    def ask(self):
        login = input("Логин: ")
        password = input("Пароль: ")
        confirmation = input("Подтверждение пароля: ")
        return login, password, confirmation
