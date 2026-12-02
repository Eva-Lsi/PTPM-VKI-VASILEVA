from src.database import DatabaseRepository
from src.parser import ForumParser

if __name__ == "__main__":
    parser = ForumParser()
    comments = parser.parse_page("https://python.su/forum/topic/43363/")
    repository = DatabaseRepository("forum.db")
    print("Сохранено сообщений:", parser.save_to_db(comments, repository))
    for comment in comments:
        print(comment["id"], comment["name"])
