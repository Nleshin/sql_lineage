import uuid
from abc import ABC, abstractmethod

from sqlalchemy import insert, Table
from sqlalchemy.orm import Session
from typing_extensions import Any

from src.setting.database import get_session


class SqlObject(ABC):
    _instance = None
    _database_table: Table
    _value_for_database_write: Any
    _is_test_mode: bool = False

    def __init__(self, dialect: str, query_id: uuid.UUID):

        self.id: uuid.UUID = uuid.uuid4()
        self.query_id: uuid.UUID = query_id
        self.dialect: str = dialect

        self._session: Session = get_session()

    @abstractmethod
    def _parse(self):
        pass

    def _insert_to_database(self, table_content: Any):
        if self._is_test_mode:
            self._database_table.schema = f"{self._database_table.schema}_test"

        insert_stmt = insert(self._database_table).values(**table_content.__dict__, id=self.id)
        try:
            self._session.execute(insert_stmt)
            self._session.commit()
        except Exception as ex:
            self._session.rollback()
            raise ValueError(f"Не удалось запись информацию в таблицу {self._database_table.name}. Ошибка: {ex}")
