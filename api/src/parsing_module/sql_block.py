import re
import uuid
from dataclasses import dataclass

import sqlglot
from typing_extensions import Union as te_Union, List, Literal, Optional, Union, Dict

from .clause import Clause
from .hint import Hint
from .join import Join
from .pivot import Pivot
from .pivot_clause import PivotClause
from .sql_object import SqlObject
from .unpivot import Unpivot
from .unpivot_clause import UnpivotClause


@dataclass(frozen=True)
class ParentIdAndType:
    parent_type: Literal["CTE", "UNION", "SUBQUERY"]
    parent_object_id: Optional[uuid.UUID] = None
    parent_subquery_id: Optional[uuid.UUID] = None
    parent_union_id: Optional[uuid.UUID] = None


class SqlBlock(SqlObject):

    block_expression: te_Union[sqlglot.expressions.CTE, sqlglot.expressions.Union, sqlglot.expressions.Subquery]
    block_type: Literal["CTE", "UNION", "SUBQUERY"]

    def __init__(self, dialect: str, query_id: uuid.UUID):
        super().__init__(dialect=dialect, query_id=query_id)

        self.select: List[Union[Clause, PivotClause, UnpivotClause]] = []
        self.hints: List[Hint] = []
        self.joins: List[Join] = []
        self.pivots: Optional[List[Pivot]] = []
        self.unpivots: Optional[List[Unpivot]] = []
        self.where: Optional[Clause] = None
        self.group_by: Optional[List[Clause]] = None
        self.having: Optional[Clause] = None
        self.order_by: Optional[List[Clause]] = None
        self._parent_ids_and_type: Optional[ParentIdAndType] = None

    def _parse(self):

        self._set_parent_ids_and_type()

        select = self.block_expression.find(sqlglot.expressions.Select)

        # Джоины
        for join_position, join in enumerate([select.args["from"]] + select.args.get("joins", []), start=1):
            self.joins.append(Join(dialect=self.dialect,
                                   query_id=self.query_id,
                                   block_expression=join,
                                   joins_processed_earlier=self.joins,
                                   join_position=join_position,
                                   **self._parent_ids_and_type.__dict__,
                                   ))
        # Колонки
        self.select = [Clause(dialect=self.dialect,
                              query_id=self.query_id,
                              block_expression=column,
                              clause="SELECT",
                              position=position,
                              joins=self.joins,
                              **self._parent_ids_and_type.__dict__,
                              ) for position, column in enumerate(select.expressions, start=1)]

        # Блоки Pivot\Unpivot
        pivots = self._get_pivots()
        if pivots:
            for position, pivot_or_unpivot_block_expression in enumerate(pivots, start=len(self.pivots) + len(self.unpivots) + 1):

                is_unpivot: bool = pivot_or_unpivot_block_expression.args["unpivot"]

                if is_unpivot:
                    self._parse_unpivot(unpivot_block_expression=pivot_or_unpivot_block_expression,
                                        unpivot_position=position,
                                        )
                else:
                    self._parse_pivot(pivot_block_expression=pivot_or_unpivot_block_expression,
                                      pivot_position=position,
                                      )

        # Блок WHERE
        if select.args.get("where"):
            self.where = Clause(dialect=self.dialect,
                                query_id=self.query_id,
                                block_expression=select.args["where"].this,
                                clause="WHERE",
                                position=1,
                                joins=self.joins,
                                **self._parent_ids_and_type.__dict__,
                                )

        # Блок GROUP BY
        if select.args.get("group"):
            self.group_by = [Clause(dialect=self.dialect,
                                    query_id=self.query_id,
                                    block_expression=column,
                                    clause="GROUP BY",
                                    position=position,
                                    joins=self.joins,
                                    **self._parent_ids_and_type.__dict__,
                                    ) for position, column in enumerate(select.args["group"], start=1)]

        # Блок HAVING
        if select.args.get("having"):
            self.having = Clause(dialect=self.dialect,
                                 query_id=self.query_id,
                                 block_expression=select.args["having"].this,
                                 clause="HAVING",
                                 position=1,
                                 joins=self.joins,
                                 **self._parent_ids_and_type.__dict__,
                                 )

        # Блок ORDER BY
        if select.args.get("order"):
            self.order_by = [Clause(dialect=self.dialect,
                                    query_id=self.query_id,
                                    block_expression=column,
                                    clause="ORDER BY",
                                    position=position,
                                    joins=self.joins,
                                    **self._parent_ids_and_type.__dict__,
                                    ) for position, column in enumerate(select.args["order"], start=1)]

        # Хинты
        if select.args.get("hint"):
            self._set_hints(block_expression=select.args["hint"])

    def _set_parent_ids_and_type(self):

        parent_object_id: Optional[uuid.UUID] = None
        parent_subquery_id: Optional[uuid.UUID] = None
        parent_union_id: Optional[uuid.UUID] = None

        if self.block_type in ("CTE", "Основной запрос"):
            parent_object_id = self.id
        elif self.block_type == "SUBQUERY":
            parent_subquery_id = self.id
        else:
            parent_union_id = self.id

        self._parent_ids_and_type = ParentIdAndType(parent_object_id=parent_object_id,
                                                    parent_subquery_id=parent_subquery_id,
                                                    parent_union_id=parent_union_id,
                                                    parent_type=self.block_type,
                                                    )

    def _get_pivots(self) -> Optional[List[sqlglot.expressions.Pivot]]:
        pivots: Optional[List[sqlglot.expressions.Pivot]] = self.block_expression.args.get("pivots")
        if not pivots and len(self.joins) == 1:
            pivots: List[sqlglot.expressions.Pivot] = self.joins[0].block_expression.this.args.get("pivots")

        return pivots

    def _parse_pivot(self, pivot_block_expression: sqlglot.expressions.Pivot, pivot_position: int):
        pivot = Pivot(dialect=self.dialect,
                      query_id=self.query_id,
                      block_expression=pivot_block_expression,
                      pivot_position=pivot_position,
                      joins=self.joins,
                      parent_type=self._parent_ids_and_type.parent_type,
                      parent_object_id=self._parent_ids_and_type.parent_object_id,
                      parent_subquery_id=self._parent_ids_and_type.parent_subquery_id,
                      )
        self.pivots.append(pivot)

        self._parse_pivot_clause(pivot=pivot)

    def _parse_pivot_clause(self, pivot: Pivot):
        for position, pivot_column in enumerate(pivot.block_expression.args["field"].expressions, start=len(self.select) + 1):
            self.select.append(PivotClause(dialect=self.dialect,
                                           query_id=self.query_id,
                                           block_expression=pivot_column,
                                           position=position,
                                           pivot=pivot,
                                           parent_type=self._parent_ids_and_type.parent_type,
                                           parent_object_id=self._parent_ids_and_type.parent_object_id,
                                           parent_subquery_id=self._parent_ids_and_type.parent_subquery_id,
                                           ))

    def _parse_unpivot(self, unpivot_block_expression: sqlglot.expressions.Pivot, unpivot_position: int):
        unpivot = Unpivot(dialect=self.dialect,
                          query_id=self.query_id,
                          block_expression=unpivot_block_expression,
                          unpivot_position=unpivot_position,
                          joins=self.joins,
                          **self._parent_ids_and_type.__dict__,
                          )
        self.unpivots.append(unpivot)

        self._parse_unpivot_clause(unpivot_block_expression=unpivot_block_expression, unpivot=unpivot)

    def _parse_unpivot_clause(self, unpivot_block_expression: sqlglot.expressions.Pivot, unpivot: Unpivot):
        unpivot_clause_columns: Dict[Literal["VALUE_COLUMN", "FOR_COLUMN"], sqlglot.expressions.Column] = {
            "VALUE_COLUMN": unpivot_block_expression.args["expressions"][0],
            "FOR_COLUMN": unpivot_block_expression.args["field"].this
        }

        for column_type, column_block_expression in unpivot_clause_columns.items():
            self.select.append(UnpivotClause(dialect=self.dialect,
                                             query_id=self.query_id,
                                             block_expression=column_block_expression,
                                             column_type=column_type,
                                             position=len(self.select) + 1,
                                             unpivot=unpivot,
                                             **self._parent_ids_and_type.__dict__,
                                             ))

    def _set_hints(self, block_expression: sqlglot.expressions.Hint):

        for hint_block in block_expression.expressions:
            if isinstance(hint_block, str):
                self._parse_hints_manually(block_expression=hint_block)
            else:
                self._parse_hints_automatically(block_expression=hint_block)

    def _parse_hints_manually(self, block_expression: str):
        """
        Парсинг хинтов вручную - если они не были распарсены пакетом sqlglot и представлены просто как строка.
        :param block_expression: Нераспарсенная пакетом sqlglot строка.
        """
        hint_matches = re.finditer(pattern=r"([A-z]*) *\((.*?)\)|[A-z]*",
                                   string=block_expression,
                                   flags=re.MULTILINE,
                                   )

        for hint_match in hint_matches:
            if hint_match.group() != "":
                hint_name = hint_match.group(1) if hint_match.group(1) else hint_match.group()
                hint_arguments_match: Optional[str] = hint_match.group(2)
                hint_arguments: List[str] = hint_arguments_match.split() if hint_arguments_match else None
                self.hints.append(Hint(hint_name=hint_name,
                                       hint_arguments=hint_arguments,
                                       dialect=self.dialect,
                                       query_id=self.query_id,
                                       **self._parent_ids_and_type.__dict__))

    def _parse_hints_automatically(self, block_expression: Union[sqlglot.expressions.Anonymous, sqlglot.expressions.Var]):
        """
        Парсинг хинтов если они были распарсены пакетом sqlglot.
        :param block_expression: Распарсенный пакетом sqlglot объект.
        """

        if block_expression.__class__ is sqlglot.expressions.Anonymous:
            hint_name = block_expression.this
        else:
            hint_name = block_expression.alias_or_name

        hint_arguments = None
        if block_expression.__class__ is sqlglot.expressions.Anonymous:
            hint_arguments = block_expression.expressions

        self.hints.append(Hint(dialect=self.dialect,
                               query_id=self.query_id,
                               hint_name=hint_name,
                               hint_arguments=hint_arguments,
                               **self._parent_ids_and_type.__dict__))
