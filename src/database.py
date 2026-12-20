import sqlite3  # Подключаем SQLite, чтобы Python мог работать с таблицей без отдельного сервера.


class DatabaseRepository:  # DatabaseRepository объединяет операции с базой. Имена пяти методов даны в задании.
    def __init__(self, path):  # При создании объекта передаём path, то есть путь к файлу или специальное имя :memory:.
        self.soedinenie = sqlite3.connect(path)  # Открываем соединение с базой и сохраняем его в текущем объекте self.
        self.soedinenie.execute(  # Передаём команду SQL, языка запросов к базе. Соседние строки Python склеит.
            "CREATE TABLE IF NOT EXISTS comments ("  # Создаём таблицу comments для комментариев, если её ещё нет.
            "id INTEGER PRIMARY KEY, "  # id служит уникальным целым номером записи.
            "name TEXT NOT NULL, "  # name хранит имя автора. NOT NULL запрещает отсутствие значения.
            "message TEXT NOT NULL)"  # message хранит обязательный текст сообщения. Скобка завершает описание таблицы.
        )  # Заканчиваем вызов execute, который выполняет команду.

    def _stroka_v_slovar(self, stroka):  # Внутренний метод превращает строку базы в словарь, то есть набор пар «ключ и значение».
        return {"id": stroka[0], "name": stroka[1], "message": stroka[2]}  # Столбцы идут с нуля. Сопоставляем три позиции с номером, автором и текстом.

    def get_by_id(self, comment_id: int):  # get_by_id ищет запись по целому номеру comment_id.
        stroka = self.soedinenie.execute(  # Отправляем запрос на чтение и сохраним одну строку.
            "SELECT id, name, message FROM comments WHERE id = ?", (comment_id,)  # Выбираем три поля по номеру. Вместо ? SQLite подставит номер из пары скобок с запятой.
        ).fetchone()  # fetchone берёт одну строку, при отсутствии вернёт None.
        return self._stroka_v_slovar(stroka) if stroka else None  # Если запись есть, возвращаем словарь. Иначе сообщаем об отсутствии через None.

    def get_by_name(self, username: str):  # get_by_name ищет все записи автора. username означает имя, str означает строку.
        stroki = self.soedinenie.execute(  # Начинаем поиск записей автора.
            "SELECT id, name, message FROM comments WHERE name = ? ORDER BY id", (username,)  # Выбираем комментарии по имени и сортируем по возрастанию номера.
        ).fetchall()  # fetchall собирает все найденные строки в список.
        return [self._stroka_v_slovar(stroka) for stroka in stroki]  # Превращаем каждую строку в словарь. Для неизвестного автора получится пустой список.

    def add(self, comment_id: int, username: str, message: str):  # add получает целый номер, имя автора и текст сообщения для новой записи.
        if type(comment_id) is not int:  # Проверяем, что тип номера именно int. Например, True здесь не подходит.
            raise TypeError("id должен быть целым числом")  # Прерываем добавление с ошибкой типа данных.
        if not isinstance(username, str) or not isinstance(message, str):  # Проверяем, что и имя, и сообщение являются строками. Достаточно одного нарушения.
            raise TypeError("name и message должны быть строками")  # Сообщаем, что ожидали текстовые данные.
        if not 0 < len(username) <= 256:  # len считает символы. Проверяем, вышла ли длина имени за пределы от 1 до 256.
            raise ValueError("name должен быть от 1 до 256 символов")  # ValueError сообщает о недопустимой длине имени.
        if not 0 < len(message) <= 8096:  # Проверяем, вышла ли длина текста за пределы от 1 до 8096 символов.
            raise ValueError("message должен быть от 1 до 8096 символов")  # Прерываем добавление при неверной длине сообщения.
        self.soedinenie.execute(  # Выполняем команду записи в базу.
            "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",  # INSERT INTO добавляет строку. Три знака ? оставляют места для данных.
            (comment_id, username, message),  # Передаём номер, имя и текст в порядке столбцов отдельно от команды.
        )  # Завершаем вызов добавления.
        self.soedinenie.commit()  # commit подтверждает изменение базы.
        return True  # Возвращаем True в знак успешного добавления.

    def update(self, comment_id: int, new_message: str):  # update меняет текст записи по её номеру. new_message означает новый текст.
        if not isinstance(new_message, str):  # Проверяем, что новое сообщение является строкой.
            raise TypeError("message должен быть строкой")  # При другом типе прерываем выполнение и объясняем ошибку.
        if not 0 < len(new_message) <= 8096:  # Проверяем нижнюю и верхнюю границы длины замены.
            raise ValueError("message должен быть от 1 до 8096 символов")  # Отклоняем пустой или слишком длинный текст.
        otvet_bazy = self.soedinenie.execute(  # Сохраняем результат выполнения команды, чтобы узнать число изменённых записей.
            "UPDATE comments SET message = ? WHERE id = ?", (new_message, comment_id)  # Меняем только текст у записи с заданным номером. Сначала передаём текст, потом номер.
        )  # Заканчиваем вызов обновления.
        self.soedinenie.commit()  # Подтверждаем изменение.
        return otvet_bazy.rowcount > 0  # rowcount считает затронутые строки. Возвращаем True, если запись нашлась.

    def delete(self, comment_id: int):  # delete удаляет одну запись по номеру.
        otvet_bazy = self.soedinenie.execute("DELETE FROM comments WHERE id = ?", (comment_id,))  # Удаляем запись с указанным id и сохраняем сведения о выполнении запроса.
        self.soedinenie.commit()  # Подтверждаем удаление.
        return otvet_bazy.rowcount > 0  # Положительное число удалённых строк означает успех, ноль означает отсутствие записи.
