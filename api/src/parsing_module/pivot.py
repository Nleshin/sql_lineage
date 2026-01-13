from dataclasses import dataclass

import sqlglot
import uuid
from typing_extensions import List, Optional, Literal

from . import model
from .column import Column
from .column_registry import ColumnRegistry, ColumnFromRegistry
from .join import Join
from .expression import Expression
from .sql_object import SqlObject


@dataclass
class ValueForDatabaseWritePivot:
    pivot_position: int
    aggregation_expression_id: uuid.UUID
    rotation_column_id: uuid.UUID
    query_id: uuid.UUID


class Pivot(SqlObject):
    _database_table = model.query_info_pivot

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: sqlglot.expressions.Pivot,
                 pivot_position: int,
                 joins: List[Join],
                 parent_type: Literal["CTE", "SUBQUERY"],
                 parent_object_id: Optional[uuid.UUID] = None,
                 parent_subquery_id: Optional[uuid.UUID] = None
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.block_type = self.block_expression.key.upper()
        self.pivot_position = pivot_position
        self._joins = joins
        self.parent_type = parent_type
        self.parent_object_id = parent_object_id
        self.parent_subquery_id = parent_subquery_id

        self.aggregate_expression: Optional[Expression] = None
        self.rotation_column: Optional[ColumnFromRegistry] = None
        self.columns: List[Column] = []

        self._parse()

    def _parse(self):
        self._set_aggregation_expression()
        self._set_rotation_column()
        self._insert_to_database(table_content=ValueForDatabaseWritePivot(pivot_position=self.pivot_position,
                                                                          aggregation_expression_id=self.aggregate_expression.id,
                                                                          rotation_column_id=self.rotation_column.column.id,
                                                                          query_id=self.query_id,
                                                                          ))

    def _set_aggregation_expression(self):
        self.aggregate_expression = Expression(block_expression=self.block_expression.args["expressions"][0],
                                               joins=self._joins,
                                               dialect=self.dialect,
                                               query_id=self.query_id, )

    def _set_rotation_column(self):
        column_registry = ColumnRegistry.get(block_expression=self.block_expression.args["field"].this,
                                             joins=self._joins,
                                             dialect=self.dialect,
                                             query_id=self.query_id, )
        self.rotation_column = column_registry.get_column()
