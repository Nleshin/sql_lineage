import uuid
from dataclasses import dataclass
from typing import TYPE_CHECKING, Union

import sqlglot
from typing_extensions import Optional, List

from . import model
from .column import Column
from .column_registry import ColumnRegistry
from .expression import Expression
from .join import Join
from .sql_object import SqlObject


if TYPE_CHECKING:
    pass


@dataclass
class ValueForDatabaseWriteUnpivotColumn:
    unpivot_id: uuid.UUID
    unpivot_column_position: int
    query_id: uuid.UUID
    column_id: Optional[uuid.UUID] = None
    expression_id: Optional[uuid.UUID] = None


class UnpivotColumn(SqlObject):
    _database_table = model.query_info_unpivot_column

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: Union[sqlglot.expressions.Column, sqlglot.expressions.PivotAlias],
                 unpivot_column_position: int,
                 joins: List[Join],
                 unpivot: "Unpivot",
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.block_type = self.block_expression.key.upper()
        self.unpivot_column_position = unpivot_column_position
        self.unpivot = unpivot
        self._joins = joins
        self.expression: Optional[Expression] = None
        self.column: Optional[Column] = None

        self._parse()

    def _parse(self):
        if isinstance(self.block_expression, sqlglot.expressions.Column):
            self._set_column()
        else:
            self._set_expression()

        self._insert_to_database(table_content=ValueForDatabaseWriteUnpivotColumn(unpivot_column_position=self.unpivot_column_position,
                                                                                  query_id=self.query_id,
                                                                                  column_id=self.column.id if self.column else None,
                                                                                  expression_id=self.expression.id if self.expression else None,
                                                                                  unpivot_id=self.unpivot.id,
                                                                                  ))

    def _set_column(self):
        column_registry = ColumnRegistry.get(block_expression=self.block_expression,
                                             joins=self._joins,
                                             dialect=self.dialect,
                                             query_id=self.query_id).get_column()
        self.column = column_registry.column

    def _set_expression(self):
        self.expression = Expression(block_expression=self.block_expression,
                                     joins=self._joins,
                                     dialect=self.dialect,
                                     query_id=self.query_id, )
