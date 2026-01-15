import uuid
from dataclasses import dataclass

import sqlglot
from typing_extensions import Union

from . import model
from .sql_block_not_union import SqlBlockNotUnion


@dataclass
class ValueForDatabaseWriteSubquery:
    raw_text: str
    query_id: uuid.UUID


class Subquery(SqlBlockNotUnion):
    _database_table = model.query_info_subquery

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: Union[sqlglot.expressions.Subquery, sqlglot.expressions.Select],
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.block_type = "SUBQUERY"

        self._parse_subquery()

    def _parse_subquery(self):
        self._insert_to_database(table_content=ValueForDatabaseWriteSubquery(query_id=self.query_id, raw_text=self.block_expression.sql(dialect=self.dialect, pretty=True)))

        self._parse_block_content()
