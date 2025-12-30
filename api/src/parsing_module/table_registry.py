import re
import uuid
from dataclasses import dataclass, field
from typing import List, Dict

import sqlglot.expressions
from typing_extensions import Union, Literal, Optional

from .table import Table

@dataclass
class TableRegistryByQuery:
    dialect: str
    query_id: uuid.UUID
    objects: List[Table] = field(default_factory=list)
    current_block_expression: Optional[Union[sqlglot.expressions.CTE, sqlglot.expressions.Table]] = None
    current_block_type: Optional[Literal["Основной запрос", "CTE", "TABLE"]] = None
    current_owner_name: Optional[str] = None
    current_table_name: Optional[str] = None
    current_table_database_link: Optional[str] = None

    _RE_TABLE_NAME_WITHOUT_DATABASE_LINK: re.Pattern = re.compile(r"([A-Z_]*) *@*([A-Z_]*)", flags=re.MULTILINE | re.IGNORECASE)

    def set_block_expression(self, block_expression: Optional[Union[sqlglot.expressions.CTE, sqlglot.expressions.Table]]):
        self.current_block_expression = block_expression
        self.current_block_type = self.current_block_expression.key.upper()
        self._set_table_owner()
        self._set_table_name_and_database_link()

    def set_block_type(self, block_type: Optional[Literal["Основной запрос", "CTE", "TABLE"]]):
        self.current_block_type = block_type

    def get_table(self) -> Table:

        for table in self.objects:
            if self._is_table_registry_earlier(table=table):
                return table
        else:
            return self._set_table()

    def _is_table_registry_earlier(self, table: Table) -> bool:
        if table.table_name == self.current_table_name:
            if table.table_type == "CTE":
                return True
            else:
                if table.table_owner == self.current_owner_name:
                    return True
        return False

    def _set_table(self) -> Table:

        table = Table(dialect=self.dialect,
                      query_id=self.query_id,
                      table_type=self.current_block_type,
                      table_owner=self.current_owner_name,
                      table_name=self.current_table_name,
                      table_database_link=self.current_table_database_link, )

        self.objects.append(table)

        return table

    def _set_table_owner(self):
        if self.current_block_type == "TABLE":
            self.current_owner_name = self.current_block_expression.db.upper() or None
        else:
            self.current_owner_name = None

    def _set_table_name_and_database_link(self):

        current_table_name = self.current_block_expression.alias_or_name.upper() if self.current_block_type == "CTE" else self.current_block_expression.name.upper()
        table_name_and_database_link = self._RE_TABLE_NAME_WITHOUT_DATABASE_LINK.search(string=current_table_name)
        self.current_table_name = table_name_and_database_link.group(1)
        self.current_table_database_link = table_name_and_database_link.group(2) or None

    def reset_on_creation(self):
        self.current_block_expression = None
        self.current_block_type = None
        self.current_owner_name = None
        self.current_table_name = None
        self.current_table_database_link = None


class TableRegistry:
    _instances: Dict[uuid.UUID, TableRegistryByQuery] = {}

    @classmethod
    def get(cls,
            query_id: uuid.UUID,
            dialect: str,
            block_expression: Optional[Union[sqlglot.expressions.CTE, sqlglot.expressions.Table]] = None,
            block_type: Optional[Literal["Основной запрос", "CTE", "TABLE"]] = None, ):

        if cls._instances.get(query_id) is None:
            instance = TableRegistryByQuery(query_id=query_id, dialect=dialect)
            cls._instances[query_id] = instance
        else:
            instance = cls._instances[query_id]
            instance.reset_on_creation()

        if block_expression:
            instance.set_block_expression(block_expression=block_expression)
        if block_type:
            instance.set_block_type(block_type=block_type)

        return instance

    @classmethod
    def reset(cls, query_id: uuid.UUID):
        del cls._instances[query_id]
