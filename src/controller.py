class Controller:
    def __init__(self, validator, storage, ui, notifier):
        self.validator = validator
        self.storage = storage
        self.ui = ui
        self.notifier = notifier

    def run(self):
        login, password, confirmation = self.ui.ask()

        saved = self.storage.select(login, password, confirmation)
        if saved is None:
            success, error = self.validator.check(login, password, confirmation)
            self.storage.insert(login, password, confirmation, success, error)
        else:
            success, error = saved

        status = "успешно" if success else error
        self.notifier.send(f"{login}: {status}")
        return success, error
