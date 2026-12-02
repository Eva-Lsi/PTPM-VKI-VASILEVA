import sqlite3


class RegistrationStorage:
    def __init__(self, path="registration.db"):
        self.db = sqlite3.connect(path)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS results ("
            "login TEXT, password TEXT, confirmation TEXT, "
            "success INTEGER, error TEXT, "
            "PRIMARY KEY (login, password, confirmation))"
        )

    def insert(self, login, password, confirmation, success, error):
        self.db.execute(
            "INSERT INTO results VALUES (?, ?, ?, ?, ?)",
            (login, password, confirmation, int(success), error),
        )
        self.db.commit()

    def select(self, login, password, confirmation):
        row = self.db.execute(
            "SELECT success, error FROM results WHERE login = ? AND password = ? AND confirmation = ?",
            (login, password, confirmation),
        ).fetchone()
        if row is None:
            return None
        return bool(row[0]), row[1]

    def remove(self, login, password, confirmation):
        self.db.execute(
            "DELETE FROM results WHERE login = ? AND password = ? AND confirmation = ?",
            (login, password, confirmation),
        )
        self.db.commit()
