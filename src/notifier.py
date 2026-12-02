from abc import ABC, abstractmethod


class Notifier(ABC):
    @abstractmethod
    def send(self, text):
        pass


class MailNotifier(Notifier):
    def send(self, text):
        print(f"Письмо на сервер отправлено: {text}")
