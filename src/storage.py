import sqlite3  # Подключаем SQLite, встроенное средство работы с небольшой базой данных.


class Khranilishche:  # Собираем операции с таблицей результатов в одном классе.
    def __init__(self, put="registration.db"):  # При создании хранилища можно передать путь. По умолчанию берём registration.db.
        self.baza = sqlite3.connect(put)  # Открываем файл базы или создаём его. self.baza хранит соединение.
        self.baza.execute(  # execute передаёт базе команду SQL. Python склеит соседние строки в одну.
            "CREATE TABLE IF NOT EXISTS results ("  # Создаём таблицу results, только если её ещё нет.
            "login TEXT, password TEXT, confirmation TEXT, "  # Три текстовых столбца для логина, пароля и повтора. Используем лишь учебные пароли.
            "success INTEGER, error TEXT, "  # Результат записываем целым числом, а причину отказа текстом.
            "PRIMARY KEY (login, password, confirmation))"  # Тройка полей служит ключом, поэтому одинаковая тройка не может повториться.
        )  # Заканчиваем вызов создания таблицы.

    def dobavit(self, login, parol, povtor, uspekh, oshibka):  # Метод добавляет введённые данные вместе с результатом проверки.
        self.baza.execute(  # Передаём базе команду на добавление.
            "INSERT INTO results VALUES (?, ?, ?, ?, ?)",  # Вставляем строку в results. Пять знаков вопроса обозначают места для значений.
            (login, parol, povtor, int(uspekh), oshibka),  # Передаём значения отдельно. int превращает True в 1, False в 0.
        )  # Завершаем команду вставки.
        self.baza.commit()  # commit подтверждает запись изменений в базе.

    def naiti(self, login, parol, povtor):  # Метод ищет ответ для одной тройки введённых значений.
        stroka = self.baza.execute(  # Запускаем поиск и сохраним найденную строку в переменной.
            "SELECT success, error FROM results WHERE login = ? AND password = ? AND confirmation = ?",  # Выбираем результат и ошибку только при совпадении всех трёх полей.
            (login, parol, povtor),  # Подставляем логин, пароль и повтор по порядку вместо трёх знаков вопроса.
        ).fetchone()  # fetchone берёт одну найденную строку или возвращает None.
        if stroka is None:  # Проверяем, что поиск ничего не дал.
            return None  # Сообщаем контроллеру об отсутствии записи.
        return bool(stroka[0]), stroka[1]  # Берём столбцы с номерами 0 и 1. bool превращает число обратно в True или False.

    def udalit(self, login, parol, povtor):  # Метод удаляет результат по трём полям.
        self.baza.execute(  # Начинаем выполнение команды удаления.
            "DELETE FROM results WHERE login = ? AND password = ? AND confirmation = ?",  # Удаляем только запись с совпадающими логином, паролем и повтором.
            (login, parol, povtor),  # Передаём базе значения для условий поиска.
        )  # Заканчиваем команду удаления.
        self.baza.commit()  # Подтверждаем удаление, чтобы изменение сохранилось.
