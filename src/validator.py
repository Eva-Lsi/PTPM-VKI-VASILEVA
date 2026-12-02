import re


class RegistrationValidator:
    BLACKLIST = {"admin", "administrator", "root", "user", "test"}

    def check(self, login, password, confirmation):
        if not login:
            return False, "Логин не может быть пустым"
        if login.lower() in self.BLACKLIST:
            return False, "Логин находится в черном списке"

        phone = re.fullmatch(r"\+\d-\d{3}-\d{3}-\d{4}", login)
        email = re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", login)
        name = re.fullmatch(r"[A-Za-z0-9_]{5,}", login)
        if not (phone or email or name):
            if len(login) < 5:
                return False, "Логин должен содержать минимум 5 символов"
            return False, "Логин может содержать только латинские буквы, цифры и знак подчеркивания"

        if not password:
            return False, "Пароль не может быть пустым"
        if len(password) < 7:
            return False, "Пароль должен содержать минимум 7 символов"
        if not re.fullmatch(r"[А-Яа-яЁё0-9!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?]+", password):
            return False, "Пароль может содержать только кириллицу, цифры и специальные символы"
        if not re.search(r"[А-ЯЁ]", password):
            return False, "Пароль должен содержать заглавную букву"
        if not re.search(r"[а-яё]", password):
            return False, "Пароль должен содержать строчную букву"
        if not re.search(r"\d", password):
            return False, "Пароль должен содержать цифру"
        if not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?]", password):
            return False, "Пароль должен содержать специальный символ"

        if password != confirmation:
            return False, "Пароль и подтверждение пароля не совпадают"
        return True, ""
