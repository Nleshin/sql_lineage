import uuid
from dataclasses import dataclass

from typing_extensions import Optional, Literal

from . import model
from .sql_object import SqlObject


@dataclass(frozen=True)
class ValueForDatabaseWriteObject:
    object_type: str
    query_id: uuid.UUID
    object_name: Optional[str] = None
    object_owner: Optional[str] = None
    database_link: Optional[str] = None


class Table(SqlObject):
    _database_table = model.query_info_object

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 table_type: Literal["Основной запрос", "CTE", "TABLE"],
                 table_name: Optional[str] = None,
                 table_owner: Optional[str] = None,
                 table_database_link: Optional[str] = None,
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.table_type = table_type
        self.table_name = table_name
        self.table_owner = table_owner
        self.table_database_link = table_database_link

        self._parse()

    def _parse(self):
        self._insert_to_database(table_content=ValueForDatabaseWriteObject(object_type=self.table_type,
                                                                           object_owner=self.table_owner,
                                                                           object_name=self.table_name,
                                                                           database_link=self.table_database_link,
                                                                           query_id=self.query_id,
                                                                           ))
