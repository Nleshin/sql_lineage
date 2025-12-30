from __future__ import annotations

import sqlglot
import uuid
from dataclasses import dataclass

from typing_extensions import Union, Optional, Literal, List, TYPE_CHECKING

from . import model
from .sql_object import SqlObject
from .table import Table
from .table_registry import TableRegistry

if TYPE_CHECKING:
    from .expression import Expression
    from .subquery import Subquery

@dataclass
class ValueForDatabaseWriteJoin:
    join_position: int
    join_type: Literal["FROM", "JOIN", "INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL JOIN", "FULL OTHER JOIN"]
    expression_id: uuid.UUID
    query_id: uuid.UUID
    join_alias: Optional[str] = None
    object_id: Optional[uuid.UUID] = None
    subquery_id: Optional[uuid.UUID] = None
    parent_object_id: Optional[uuid.UUID] = None
    parent_union_id: Optional[uuid.UUID] = None
    parent_subquery_id: Optional[uuid.UUID] = None


class Join(SqlObject):
    _database_table = model.query_info_join

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: Union[sqlglot.expressions.From, sqlglot.expressions.Join],
                 join_position: int,
                 joins_processed_earlier: list,
                 parent_type: Literal["CTE", "UNION", "SUBQUERY"],
                 parent_object_id: Optional[uuid.UUID] = None,
                 parent_union_id: Optional[uuid.UUID] = None,
                 parent_subquery_id: Optional[uuid.UUID] = None
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.join_position = join_position
        self.parent_object_id = parent_object_id
        self.parent_union_id = parent_union_id
        self.parent_subquery_id = parent_subquery_id
        self.parent_type = parent_type

        self.join_type: Optional[Literal["FROM", "JOIN", "INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL JOIN", "FULL OTHER JOIN"]] = None
        self._joins_processed_earlier: List[Join] = joins_processed_earlier
        self.join_alias: Optional[str] = None
        self.table: Optional[Table] = None
        self.subquery: Optional[Subquery] = None
        self.condition: Optional[Expression] = None

        self._parse()

    def _parse(self):
        self.join_type = "FROM" if self.join_position == 1 else self._get_join_type()
        self.join_alias = self._get_join_alias()

        if isinstance(self.block_expression.this, sqlglot.expressions.Subquery):
            from .subquery import Subquery
            self.subquery = Subquery(block_expression=self.block_expression.this,
                                     dialect=self.dialect,
                                     query_id=self.query_id, )
        else:
            table_registry = TableRegistry.get(block_expression=self.block_expression.this, query_id=self.query_id, dialect=self.dialect)
            self.table = table_registry.get_table()

        if self.join_type != "FROM":
            self._set_condition()

        self._value_for_database_write = ValueForDatabaseWriteJoin(join_position=self.join_position,
                                                                   join_type=self.join_type,
                                                                   join_alias=self.join_alias,
                                                                   expression_id=self.condition.id if self.condition else None,
                                                                   object_id=self.table.id if self.table else None,
                                                                   subquery_id=self.subquery.id if self.subquery else None,
                                                                   parent_object_id=self.parent_object_id,
                                                                   parent_union_id=self.parent_union_id,
                                                                   parent_subquery_id=self.parent_subquery_id,
                                                                   query_id=self.query_id,
                                                                   )

        self._insert_to_database(table_content=self._value_for_database_write)

    def _get_join_type(self):
        join_side = self.block_expression.args.get("side", "").upper()
        join_kind = self.block_expression.args.get("kind", "").upper()
        return " ".join(f"{join_side} {join_kind} JOIN".split())

    def _get_join_alias(self):
        return self.block_expression.this.alias if self.block_expression.this.alias != "" else None

    def _set_condition(self):
        from .expression import Expression
        self.condition = Expression(block_expression=self.block_expression.args["on"],
                                    joins=self._joins_processed_earlier + [self],
                                    dialect=self.dialect,
                                    query_id=self.query_id, )
