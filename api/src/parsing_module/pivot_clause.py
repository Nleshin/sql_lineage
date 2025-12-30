import uuid

import sqlglot
from typing_extensions import Union, Literal, Optional

from src.parsing_module.sql_object import SqlObject

from . import model
from .clause import ValueForDatabaseWriteClause
from .column import Column
from .column_registry import ColumnRegistry, ColumnFromRegistry
from .pivot import Pivot


class PivotClause(SqlObject):
    _database_table = model.query_info_clause

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: Union[sqlglot.expressions.Literal, sqlglot.expressions.PivotAlias],
                 position: int,
                 pivot: Pivot,
                 parent_type: Literal["CTE", "SUBQUERY"],
                 parent_object_id: Optional[uuid.UUID] = None,
                 parent_subquery_id: Optional[uuid.UUID] = None
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.position = position
        self.pivot = pivot
        self.parent_type = parent_type
        self.parent_object_id = parent_object_id
        self.parent_subquery_id = parent_subquery_id

        self.clause = "PIVOT"

        self.column_from_registry: Optional[ColumnFromRegistry] = None
        self.column: Optional[Column] = None

        self._parse()

    def _parse(self):
        self.column_from_registry = ColumnRegistry.get(dialect=self.dialect, query_id=self.query_id).set_pivot_column(column_name=self.block_expression.alias_or_name, pivot=self.pivot)
        self.column = self.column_from_registry.column

        self._insert_to_database(table_content=ValueForDatabaseWriteClause(clause=self.clause,
                                                                           position=self.position,
                                                                           column_id=self.column.id if self.column else None,
                                                                           parent_object_id=self.parent_object_id,
                                                                           parent_subquery_id=self.parent_subquery_id,
                                                                           query_id=self.query_id,
                                                                           ))
