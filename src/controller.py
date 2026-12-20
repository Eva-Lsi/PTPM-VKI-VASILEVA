class Controller:  # Контроллер управляет регистрацией и связывает четыре части программы.
    def __init__(self, proverka, khranilishche, vvod, uvedomitel):  # При создании объекта получаем четыре помощника. self означает этот объект.
        self.proverka = proverka  # Сохраняем у него проверку логина и пароля.
        self.khranilishche = khranilishche  # Запоминаем объект для работы с базой.
        self.vvod = vvod  # Запоминаем, откуда спрашивать данные.
        self.uvedomitel = uvedomitel  # Запоминаем, кому передавать сообщение.

    def zapustit(self):  # Объявляем метод, который проводит одну попытку регистрации.
        login, parol, povtor = self.vvod.sprosit()  # Получаем три ответа и раскладываем их по переменным слева направо.
        zapis = self.khranilishche.naiti(login, parol, povtor)  # Ищем в базе результат именно для этой тройки значений.
        if zapis is None:  # None значит, что записи нет. Даже сохранённый отказ считается записью.
            uspekh, oshibka = self.proverka.proverit(login, parol, povtor)  # Проверяем данные и получаем два значения, признак успеха и причину отказа.
            self.khranilishche.dobavit(login, parol, povtor, uspekh, oshibka)  # Записываем введённую тройку и оба результата в базу.
        else:  # Иначе запись уже существует.
            uspekh, oshibka = zapis  # Берём из неё готовый ответ и пропускаем повторную проверку.

        status = "успешно" if uspekh else oshibka  # При успехе выбираем слово «успешно», при отказе берём текст ошибки.
        self.uvedomitel.otpravit(f"{login}: {status}")  # Подставляем логин и статус в строку и передаём уведомителю.
        return uspekh, oshibka  # Возвращаем вызывающему коду пару из признака успеха и текста ошибки.
