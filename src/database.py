import sqlite3


class DatabaseRepository:
    def __init__(self, path):
        self.connection = sqlite3.connect(path)
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS comments ("
            "id INTEGER PRIMARY KEY, "
            "name TEXT NOT NULL, "
            "message TEXT NOT NULL)"
        )

    def _row_to_dict(self, row):
        return {"id": row[0], "name": row[1], "message": row[2]}

    def get_by_id(self, comment_id: int):
        row = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE id = ?", (comment_id,)
        ).fetchone()
        return self._row_to_dict(row) if row else None

    def get_by_name(self, username: str):
        rows = self.connection.execute(
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id", (username,)
        ).fetchall()
        return [self._row_to_dict(row) for row in rows]

    def add(self, comment_id: int, username: str, message: str):
        if type(comment_id) is not int:
            raise TypeError("id должен быть целым числом")
        if not isinstance(username, str) or not isinstance(message, str):
            raise TypeError("name и message должны быть строками")
        if not 0 < len(username) <= 256:
            raise ValueError("name должен быть от 1 до 256 символов")
        if not 0 < len(message) <= 8096:
            raise ValueError("message должен быть от 1 до 8096 символов")
        self.connection.execute(
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
            (comment_id, username, message),
        )
        self.connection.commit()
        return True

    def update(self, comment_id: int, new_message: str):
        if not isinstance(new_message, str):
            raise TypeError("message должен быть строкой")
        if not 0 < len(new_message) <= 8096:
            raise ValueError("message должен быть от 1 до 8096 символов")
        cursor = self.connection.execute(
            "UPDATE comments SET message = ? WHERE id = ?", (new_message, comment_id)
        )
        self.connection.commit()
        return cursor.rowcount > 0

    def delete(self, comment_id: int):
        cursor = self.connection.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
        self.connection.commit()
        return cursor.rowcount > 0
