import uuid

import sqlglot
from typing_extensions import Optional, Literal

from . import model
from .clause import ValueForDatabaseWriteClause
from .column import Column
from .column_registry import ColumnFromRegistry, ColumnRegistry
from .sql_object import SqlObject
from .unpivot import Unpivot


class UnpivotClause(SqlObject):
    _database_table = model.query_info_clause

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: sqlglot.expressions.Column,
                 column_type: Literal["VALUE_COLUMN", "FOR_COLUMN"],
                 position: int,
                 unpivot: Unpivot,
                 parent_type: Literal["CTE", "UNION", "SUBQUERY"],
                 parent_object_id: Optional[uuid.UUID] = None,
                 parent_union_id: Optional[uuid.UUID] = None,
                 parent_subquery_id: Optional[uuid.UUID] = None
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.column_type = column_type
        self.position = position
        self.unpivot = unpivot
        self.parent_type = parent_type
        self.parent_object_id = parent_object_id
        self.parent_union_id = parent_union_id
        self.parent_subquery_id = parent_subquery_id

        self.clause = "UNPIVOT"

        self.column_from_registry: Optional[ColumnFromRegistry] = None
        self.column: Optional[Column] = None

        self._parse()

    def _parse(self):
        self._set_column()
        self._insert_to_database(table_content=ValueForDatabaseWriteClause(clause=self.clause,
                                                                           position=self.position,
                                                                           column_id=self.column.id if self.column else None,
                                                                           parent_object_id=self.parent_object_id,
                                                                           parent_union_id=self.parent_union_id,
                                                                           parent_subquery_id=self.parent_subquery_id,
                                                                           query_id=self.query_id,
                                                                           ))

    def _set_column(self):
        self.column_from_registry = ColumnRegistry.get(dialect=self.dialect, query_id=self.query_id).set_unpivot_column(column_name=self.block_expression.alias_or_name, unpivot=self.unpivot)
        self.column = self.column_from_registry.column
