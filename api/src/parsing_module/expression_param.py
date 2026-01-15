import uuid
from dataclasses import dataclass

import sqlglot.expressions
from typing_extensions import Optional, Union

from . import model
from .column import Column
from .join import Join
from .sql_object import SqlObject


@dataclass(frozen=True)
class ValueForDatabaseWriteExpression:
    raw_text: str
    expression_type: str
    query_id: uuid.UUID
    is_not: bool = False
    column_id: Optional[uuid.UUID] = None
    join_id: Optional[uuid.UUID] = None
    subquery_id: Optional[uuid.UUID] = None
    expression_value: Optional[str] = None
    parent_id: Optional[uuid.UUID] = None
    expression_id: Optional[uuid.UUID] = None


class ExpressionCharacteristic(SqlObject):
    _database_table = model.query_info_expression

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: Union[sqlglot.expressions.Column, sqlglot.expressions.Literal],
                 is_not: bool = False,
                 parent_id: Optional[uuid.UUID] = None,
                 block_type: Optional[str] = None,
                 column: Optional[Column] = None,
                 join: Optional[Join] = None,
                 value: Optional[str] = None,
                 subquery: Optional[str] = None,
                 expression_id: Optional[uuid.UUID] = None,
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.block_type = block_type if block_type else block_expression.key.upper()
        self.is_not = is_not
        self.column = column
        self.join = join
        self.value = value
        self.subquery = subquery
        self.parent_id = parent_id
        self.expression_id = expression_id
        if not self.expression_id:
            self.expression_id = self.id

        self._parse()

    def _parse(self):
        self._insert_to_database(table_content=ValueForDatabaseWriteExpression(raw_text=self.block_expression.sql(dialect=self.dialect, pretty=True),
                                                                               expression_type=self.block_type,
                                                                               is_not=self.is_not,
                                                                               query_id=self.query_id,
                                                                               column_id=self.column.id if self.column else None,
                                                                               join_id=self.join.id if self.join else None,
                                                                               subquery_id=self.subquery.id if self.subquery else None,
                                                                               expression_value=self.value,
                                                                               parent_id=self.parent_id,
                                                                               expression_id=self.expression_id,
                                                                               ))
