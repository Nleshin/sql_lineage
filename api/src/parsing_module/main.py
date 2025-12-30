import uuid
from pathlib import Path

from .query import Query


def parse(sql_script: str) -> uuid.UUID:
    """
    :param sql_script: SQL скрипт, который нужно распарсить
    """
    return Query().parse_query(sql_script=sql_script)


if __name__ == "__main__":
    with open(Path("/parsing_modules_old\queries") / "query_3.sql", encoding="UTF-8") as file:
        parse(sql_script=file.read())
