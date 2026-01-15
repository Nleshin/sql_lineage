import uuid
from dataclasses import dataclass

import sqlglot
from typing_extensions import Union as te_Union, Literal, Optional

from . import model
from .clause import Clause
from .column_registry import ColumnRegistry
from .expression_param import ExpressionCharacteristic
from .sql_block import SqlBlock


@dataclass(frozen=True)
class ValueForDatabaseWriteUnion:
    union_position: int
    raw_text: str
    query_id: uuid.UUID
    parent_object_id: Optional[uuid.UUID] = None
    parent_subquery_id: Optional[uuid.UUID] = None


class Union(SqlBlock):
    _database_table = model.query_info_union

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: te_Union[sqlglot.expressions.Subquery, sqlglot.expressions.Union],
                 position: int,
                 parent_type: Literal["CTE", "SUBQUERY"],
                 parent_object_id: Optional[uuid.UUID] = None,
                 parent_subquery_id: Optional[uuid.UUID] = None,
                 ):

        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.block_type: str = block_expression.key.upper()
        self.position = position

        self.parent_type = parent_type
        self.parent_object_id = parent_object_id
        self.parent_subquery_id = parent_subquery_id

        self._parse_union()

    def _parse_union(self):
        self._value_for_database_write = ValueForDatabaseWriteUnion(union_position=self.position,
                                                                    parent_object_id=self.parent_object_id,
                                                                    parent_subquery_id=self.parent_subquery_id,
                                                                    query_id=self.query_id, 
                                                                    raw_text=self.block_expression.sql(dialect=self.dialect, pretty=True))
        self._insert_to_database(table_content=self._value_for_database_write)

        super()._parse()

        self._registry_union_columns()

    def _registry_union_columns(self):

        for select_column in self.select:
            column_name = self._get_column_name_from_select_clause(select_clause=select_column)
            if column_name != "*" and column_name:
                ColumnRegistry.get(dialect=self.dialect, query_id=self.query_id).set_union_column(column_name=column_name, union=self)

    @staticmethod
    def _get_column_name_from_select_clause(select_clause: Clause) -> str:
        if select_clause.column:
            column_name = select_clause.column.column_name
        else:
            if isinstance(select_clause.expression, ExpressionCharacteristic):
                column_name = select_clause.expression.value
            else:
                column_name = select_clause.expression.expression_params.value

        return column_name
