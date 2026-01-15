import sqlglot.expressions
from sqlalchemy import UUID
from typing_extensions import List, Optional, Literal, Union as tx_Union

from .clause import Clause
from .column_registry import ColumnRegistry
from .expression_param import ExpressionCharacteristic
from .pivot_clause import PivotClause
from .sql_block_not_union import SqlBlockNotUnion
from .table_registry import TableRegistry, TableRegistryByQuery
from .union import Union
from .unpivot_clause import UnpivotClause


class CTE(SqlBlockNotUnion):
    """
    Обработка верхнеуровневых блоков - Запроса конечной выборки или CTE.
    """

    def __init__(self,
                 dialect: str,
                 query_id: UUID,
                 block_expression: tx_Union[sqlglot.expressions.CTE, sqlglot.expressions],
                 block_type: Optional[Literal["Основной запрос"]] = None,
                 ):

        super().__init__(dialect=dialect, query_id=query_id)

        self.block_expression = block_expression
        self.block_type: Optional[str] = block_type if block_type else self.block_expression.key.upper()

        self.name: Optional[str] = None
        self.unions: List[Union] = []

        self._parse_cte()

    def _parse_cte(self):
        self._cte_from_registry = TableRegistry.get(block_expression=self.block_expression,
                                                    block_type=self.block_type,
                                                    query_id=self.query_id,
                                                    dialect=self.dialect
                                                    ).get_table()
        self.id = self._cte_from_registry.id
        self.name = self._cte_from_registry.table_name

        self._parse_block_content()
        self._registry_cte_columns()

    def _registry_cte_columns(self):

        for select_column in self._get_cte_columns_for_registry():
            if isinstance(select_column, Clause):
                column_name = self._get_column_name_from_select_clause(select_clause=select_column)
                if column_name != "*":
                    ColumnRegistry.get(dialect=self.dialect, query_id=self.query_id).set_cte_column(column_name=column_name, cte=self._cte_from_registry)

    def _get_cte_columns_for_registry(self) -> List[tx_Union[Clause, PivotClause, UnpivotClause]]:
        if len(self.unions) == 0:
            return self.select
        else:
            select_column_names = []
            select_columns = []
            for union in self.unions:
                for select_column in union.select:
                    column_name = self._get_column_name_from_select_clause(select_clause=select_column)
                    if column_name and column_name not in select_column_names:
                        select_column_names.append(column_name)
                        select_columns.append(select_column)
            del select_column_names
            return select_columns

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




