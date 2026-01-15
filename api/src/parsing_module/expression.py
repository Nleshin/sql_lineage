import uuid
from dataclasses import dataclass

import sqlglot.expressions
from sqlalchemy.dialects.mssql.aioodbc import dialect
from typing_extensions import Optional, Union, List, TYPE_CHECKING

from . import model
from .column_registry import ColumnRegistry
from .expression_param import ExpressionCharacteristic
from .join import Join
from .sql_object import SqlObject

if TYPE_CHECKING:
    from .clause import Clause


@dataclass(frozen=True)
class ExpressionPart:
    expression: List[sqlglot.expressions.Expression]
    expression_type: Optional[str] = None


class Expression(SqlObject):
    """
    TODO: Сейчас ключи типа ifs, partition_by пропускаются, т.к. они представляют массив и построить строку через метод sql нельзя.
    """
    _database_table = model.query_info_expression

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 block_expression: Union[sqlglot.expressions.Alias, sqlglot.expressions.PivotAlias, sqlglot.expressions.Not, sqlglot.expressions.Expression],
                 joins: List[Join],
                 block_type: Optional[str] = None,
                 parent_id: Optional[uuid.UUID] = None,
                 expression_id: Optional[uuid.UUID] = None,
                 ):

        super().__init__(dialect=dialect, query_id=query_id)

        self.is_not = False
        if isinstance(block_expression, sqlglot.expressions.Not):
            self.is_not = True
            self.block_expression = block_expression.this
        else:
            self.block_expression = block_expression

        self.block_type = block_type if block_type else self.block_expression.key.upper()

        self._joins = joins

        self.parent_id = parent_id
        self.expression_id: Optional[uuid.UUID] = expression_id

        self.expression_params: Optional[ExpressionCharacteristic] = None
        self.expression_parts_raw: List[ExpressionPart] = []
        self.expression_parts: List[Union[ExpressionCharacteristic, Expression, Clause]] = []

        self.output_name: Optional[str] = None

        self._parse()

    def _parse(self):

        self._set_output_name()

        self.expression_params = ExpressionCharacteristic(block_expression=self.block_expression,
                                                          is_not=self.is_not,
                                                          parent_id=self.parent_id,
                                                          value=self.output_name,
                                                          dialect=self.dialect,
                                                          query_id=self.query_id,
                                                          expression_id=self.expression_id, )
        self.id = self.expression_params.id
        self.expression_id = self.expression_params.expression_id

        self._get_expressions_parts()
        self._parse_content()

    def _set_output_name(self):
        if any(isinstance(self.block_expression, class_) for class_ in (sqlglot.expressions.Alias, sqlglot.expressions.PivotAlias)):
            self.output_name = self.block_expression.output_name.upper()

    def _get_expressions_parts(self):

        for expression_key, expression in self.block_expression.args.items():

            if expression:

                expression_type = None
                if expression_key not in ("this", "expression") and not isinstance(expression, list):
                    expression_type = expression_key.upper()

                self.expression_parts_raw.append(ExpressionPart(expression_type=expression_type, expression=expression if isinstance(expression, list) else [expression]))

    def _parse_content(self):

        for expression_part in self.expression_parts_raw:
            for expression in expression_part.expression:
                self.expression_parts.append(self._parse_expression_part_depend_on_type(expression=expression, expression_type=expression_part.expression_type))

    def _parse_expression_part_depend_on_type(self, expression: Optional[sqlglot.expressions.Expression], expression_type: Optional[str]):

        expression_part = None

        if isinstance(expression, sqlglot.expressions.Column):
            expression_part = self._parse_column_type_expression(expression=expression)

        elif any(isinstance(expression, sqlglot_class) for sqlglot_class in (sqlglot.expressions.Literal, sqlglot.expressions.Null, sqlglot.expressions.Neg)):
            expression_part = self._parse_value_type_expression(expression=expression, expression_type=expression_type)

        elif isinstance(expression, sqlglot.expressions.Select):
            expression_part = self._parse_subquery_expression_type(expression=expression)

        elif isinstance(expression, sqlglot.expressions.Expression):
            expression_part = self._parse_nested_expression(expression=expression, expression_type=expression_type)

        self.expression_parts.append(expression_part)

    def _parse_column_type_expression(self, expression: sqlglot.expressions.Column) -> ExpressionCharacteristic:
        column_registry = ColumnRegistry.get(block_expression=expression,
                                             joins=self._joins,
                                             dialect=self.dialect,
                                             query_id=self.query_id, )
        expression_column = column_registry.get_column()
        return ExpressionCharacteristic(block_expression=expression,
                                        column=expression_column.column,
                                        join=expression_column.join,
                                        parent_id=self.id,
                                        dialect=self.dialect,
                                        query_id=self.query_id,
                                        expression_id=self.expression_id, )

    def _parse_value_type_expression(self,
                                     expression: Union[sqlglot.expressions.Literal,
                                                       sqlglot.expressions.Null,
                                                       sqlglot.expressions.Neg],
                                     expression_type: Optional[str],
                                     ) -> ExpressionCharacteristic:

        return ExpressionCharacteristic(block_expression=expression,
                                        block_type=expression_type if expression_type else "VALUE",
                                        value=expression.sql(dialect=self.dialect),
                                        parent_id=self.id,
                                        dialect=self.dialect,
                                        query_id=self.query_id,
                                        expression_id=self.expression_id, )

    def _parse_subquery_expression_type(self, expression: sqlglot.expressions.Select):
        from .subquery import Subquery
        subquery = Subquery(block_expression=expression, dialect=self.dialect, query_id=self.query_id)
        return ExpressionCharacteristic(block_expression=expression,
                                        subquery=subquery,
                                        parent_id=self.id,
                                        dialect=self.dialect,
                                        query_id=self.query_id,
                                        expression_id=self.expression_id, )

    def _parse_nested_expression(self, expression: sqlglot.expressions.Expression, expression_type: Optional[str]):
        return Expression(block_expression=expression,
                          block_type=expression_type,
                          joins=self._joins,
                          parent_id=self.id,
                          dialect=self.dialect,
                          query_id=self.query_id,
                          expression_id=self.expression_id, )