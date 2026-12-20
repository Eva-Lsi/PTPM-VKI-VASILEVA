import requests  # Подключаем requests для загрузки страницы из интернета.
from bs4 import BeautifulSoup  # Берём BeautifulSoup, чтобы искать нужные части в HTML, разметке страницы.


class ForumParser:  # ForumParser извлекает данные форума и умеет передать их в базу.
    ZAGOLOVKI = {  # Создаём словарь заголовков, то есть сведений для сервера при запросе.
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "  # User-Agent сообщает серверу, какой программой представляется клиент.
                      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"  # Продолжаем ту же строку с названием и версией браузера.
    }  # Закрываем словарь заголовков.

    def razobrat_html(self, html):  # Принимаем готовую разметку. Она может прийти с сайта или из учебного файла.
        stranitsa = BeautifulSoup(html, "lxml")  # С помощью lxml разбираем текст страницы на вложенные элементы.
        kommentarii = []  # Готовим пустой список результатов.
        for blok in stranitsa.find_all("div", class_="blockpost"):  # Находим все блоки div с меткой blockpost. Перебираем каждый пост отдельно.
            soobshchenie = blok.find("div", class_="postmsg")  # Внутри поста ищем блок postmsg с текстом.
            for pometka in soobshchenie.find_all(class_="postedit"):  # Перебираем служебные пометки postedit внутри текста.
                pometka.decompose()  # Удаляем пометку о редактировании вместе с её содержимым.
            kommentarii.append({  # Начинаем добавлять в список один словарь с тремя полями.
                "id": int(blok["id"].lstrip("p")),  # Убираем начальную p из номера вроде p200101 и переводим остаток в число.
                "name": blok.find("strong", class_="username").text.strip(),  # Находим имя автора, берём текст без разметки и убираем пробелы по краям.
                "message": soobshchenie.decode_contents().strip(),  # Берём содержимое сообщения вместе с внутренней разметкой, убираем пробелы по краям.
            })  # Заканчиваем словарь и его добавление в список.
        return kommentarii  # Возвращаем все найденные записи. Здесь в базу ещё ничего не записывали.

    def parse_page(self, url: str):  # parse_page принимает адрес страницы как строку.
        otvet = requests.get(url, headers=self.ZAGOLOVKI, timeout=10)  # Загружаем страницу с заголовками и ограничиваем ожидание ответа по сети десятью секундами без данных.
        otvet.raise_for_status()  # Если сервер сообщил об ошибке, например 404, прерываем обработку.
        otvet.encoding = "utf-8"  # Указываем кодировку UTF-8 для правильного чтения русских букв.
        return self.razobrat_html(otvet.text)  # Передаём загруженный текст в тот же разбор, что используется для файла.

    def save_to_db(self, parsed_data, repository):  # save_to_db получает список разобранных записей и объект для работы с базой.
        for zapis in parsed_data:  # Берём по одному комментарию из списка.
            if repository.get_by_id(zapis["id"]) is None:  # Ищем номер в таблице. None означает, что записи пока нет.
                repository.add(zapis["id"], zapis["name"], zapis["message"])  # Для нового номера добавляем номер, автора и текст.
            else:  # Иначе такой номер уже есть.
                repository.update(zapis["id"], zapis["message"])  # Обновляем текст у существующего номера, сохраняя автора.
        return len(parsed_data)  # Возвращаем количество обработанных записей, включая обновлённые.
