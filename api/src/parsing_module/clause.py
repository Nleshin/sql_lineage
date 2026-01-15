import uuid
from dataclasses import dataclass

import sqlglot.expressions
from typing_extensions import Union, List, Optional, Literal

from src.parsing_module import model
from src.parsing_module.column import Column
from src.parsing_module.column_registry import ColumnRegistry
from src.parsing_module.expression import Expression
from src.parsing_module.expression_param import ExpressionCharacteristic
from src.parsing_module.join import Join
from src.parsing_module.pivot import Pivot
from src.parsing_module.unpivot import Unpivot
from src.parsing_module.sql_object import SqlObject


@dataclass(frozen=True)
class ValueForDatabaseWriteClause:
    clause: Literal["SELECT", "GROUP BY", "ORDER BY"]
    position: int
    query_id: uuid.UUID
    column_id: Optional[uuid.UUID] = None
    expression_id: Optional[uuid.UUID] = None
    join_id: Optional[uuid.UUID] = None
    parent_object_id: Optional[uuid.UUID] = None
    parent_union_id: Optional[uuid.UUID] = None
    parent_subquery_id: Optional[uuid.UUID] = None


class Clause(SqlObject):
    """
    Одина единица одного из блоков: Select, Where, Order By, Group By, Having.
    """
    _database_table = model.query_info_clause

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: Union[sqlglot.expressions.Column,
                                         sqlglot.expressions.Alias,
                                         sqlglot.expressions.Literal,
                                         sqlglot.expressions.Expression
                                         ],
                 clause: str,
                 position: int,
                 joins: List[Join],
                 parent_type: Literal["CTE", "UNION", "SUBQUERY"],
                 pivots: Optional[List[Pivot]] = None,
                 unpivots: Optional[List[Unpivot]] = None,
                 parent_object_id: Optional[uuid.UUID] = None,
                 parent_union_id: Optional[uuid.UUID] = None,
                 parent_subquery_id: Optional[uuid.UUID] = None
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.clause = clause
        self.position = position
        self._joins = joins
        self._pivots = pivots
        self._unpivots = unpivots
        self.parent_type = parent_type
        self.parent_object_id = parent_object_id
        self.parent_union_id = parent_union_id
        self.parent_subquery_id = parent_subquery_id

        self.column: Optional[Column] = None
        self.join: Optional[Join] = None
        self.expression: Optional[Union[Expression, ExpressionCharacteristic]] = None

        self._parse()

    def _parse(self):

        if isinstance(self.block_expression, sqlglot.expressions.Column):
            self._parse_column()
        elif any(isinstance(self.block_expression, possible_class) for possible_class in (sqlglot.expressions.Literal, sqlglot.expressions.Star)):
            self._parse_value()
        else:
            self._parse_expression()

        self._insert_to_database(table_content=ValueForDatabaseWriteClause(clause=self.clause,
                                                                           position=self.position,
                                                                           column_id=self.column.id if self.column else None,
                                                                           expression_id=self.expression.id if self.expression else None,
                                                                           join_id=self.join.id if self.join else None,
                                                                           parent_object_id=self.parent_object_id,
                                                                           parent_union_id=self.parent_union_id,
                                                                           parent_subquery_id=self.parent_subquery_id,
                                                                           query_id=self.query_id,
                                                                           ))

    def _parse_column(self):
        column_registry = ColumnRegistry.get(block_expression=self.block_expression,
                                             joins=self._joins,
                                             pivots=self._pivots,
                                             unpivots=self._unpivots,
                                             dialect=self.dialect,
                                             query_id=self.query_id, )
        column_from_registry = column_registry.get_column()
        self.column = column_from_registry.column
        self.join = column_from_registry.join

    def _parse_value(self):
        if isinstance(self.block_expression, sqlglot.expressions.Star):
            value = "*"
        else:
            value = self.block_expression.sql(dialect=self.dialect)
        self.expression = ExpressionCharacteristic(block_expression=self.block_expression,
                                                   block_type="VALUE",
                                                   value=value,
                                                   dialect=self.dialect,
                                                   query_id=self.query_id, )

    def _parse_expression(self):
        self.expression = Expression(block_expression=self.block_expression,
                                     joins=self._joins,
                                     dialect=self.dialect,
                                     query_id=self.query_id, )
