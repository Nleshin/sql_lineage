import uuid
from dataclasses import dataclass

import sqlglot
from typing_extensions import Optional, List, Literal

from . import model
from .column import Column
from .join import Join
from .sql_object import SqlObject
from .unpivot_column import UnpivotColumn

@dataclass
class ValueForDatabaseWriteUnpivot:
    unpivot_position: int
    query_id: uuid.UUID

class Unpivot(SqlObject):
    _database_table = model.query_info_unpivot

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: sqlglot.expressions.Pivot,
                 unpivot_position: int,
                 joins: List[Join],
                 parent_type: Literal["CTE", "UNION", "SUBQUERY"],
                 parent_object_id: Optional[uuid.UUID] = None,
                 parent_subquery_id: Optional[uuid.UUID] = None,
                 parent_union_id: Optional[uuid.UUID] = None,
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.unpivot_position = unpivot_position
        self._joins = joins
        self.parent_type = parent_type
        self.parent_object_id = parent_object_id
        self.parent_subquery_id = parent_subquery_id
        self.parent_union_id = parent_union_id

        self.value_column: Optional[Column] = None
        self.for_column: Optional[Column] = None
        self.columns: List[UnpivotColumn] = []

        self._parse()

    def _parse(self):
        self._set_unpivot_columns()

        self._insert_to_database(table_content=ValueForDatabaseWriteUnpivot(unpivot_position=self.unpivot_position, query_id=self.query_id))

    def _set_unpivot_columns(self):
        for unpivot_column_position, unpivot_column_expression in enumerate(self.block_expression.args["field"].expressions, start=1):
            self.columns.append(UnpivotColumn(block_expression=unpivot_column_expression,
                                              unpivot_column_position=unpivot_column_position,
                                              joins=self._joins,
                                              unpivot=self,
                                              dialect=self.dialect,
                                              query_id=self.query_id, ))

