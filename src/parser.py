import requests
from bs4 import BeautifulSoup


class ForumParser:
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    }

    def parse_html(self, html):
        soup = BeautifulSoup(html, "lxml")
        comments = []
        for block in soup.find_all("div", class_="blockpost"):
            message = block.find("div", class_="postmsg")
            for note in message.find_all(class_="postedit"):
                note.decompose()
            comments.append({
                "id": int(block["id"].lstrip("p")),
                "name": block.find("strong", class_="username").text.strip(),
                "message": message.decode_contents().strip(),
            })
        return comments

    def parse_page(self, url: str):
        response = requests.get(url, headers=self.HEADERS, timeout=10)
        response.raise_for_status()
        response.encoding = "utf-8"
        return self.parse_html(response.text)

    def save_to_db(self, parsed_data, repository):
        for comment in parsed_data:
            if repository.get_by_id(comment["id"]) is None:
                repository.add(comment["id"], comment["name"], comment["message"])
            else:
                repository.update(comment["id"], comment["message"])
        return len(parsed_data)
