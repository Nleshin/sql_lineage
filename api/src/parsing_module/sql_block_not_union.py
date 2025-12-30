import sqlglot
from sqlalchemy import UUID
from typing_extensions import Union as te_Union, Literal, List, Optional

from .sql_block import SqlBlock
from .union import Union


class SqlBlockNotUnion(SqlBlock):
    block_expression: te_Union[sqlglot.expressions.CTE, sqlglot.expressions.Subquery]
    block_type: Literal["CTE", "SUBQUERY"]

    def __init__(self,
                 dialect: str,
                 query_id: UUID,
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

    def _parse_block_content(self):

        # Обработка UNION\UNION_ALL
        union_blocks: Optional[List[sqlglot.expressions.Union]] = []
        child_block = self.block_expression if isinstance(self.block_expression, sqlglot.expressions.Union) else self.block_expression.this

        while isinstance(child_block, sqlglot.expressions.Union):
            child_union_block: sqlglot.expressions.Expression = child_block.this
            # Если это последний Union - в нем содержится информация сразу о двух подзапросах, иначе об одном
            if not isinstance(child_union_block, sqlglot.expressions.Union):
                union_1 = child_union_block
                union_2 = child_block.expression
                union_blocks += [union_1, union_2]
            else:
                union_blocks.append(child_block.expression)
            child_block = child_block.this
        if len(union_blocks) > 0:
            self._set_parent_ids_and_type()
            self.unions = [Union(dialect=self.dialect,
                                 query_id=self.query_id,
                                 block_expression=union_block,
                                 position=position,
                                 parent_type=self._parent_ids_and_type.parent_type,
                                 parent_object_id=self._parent_ids_and_type.parent_object_id,
                                 parent_subquery_id=self._parent_ids_and_type.parent_subquery_id,
                                 ) for position, union_block in enumerate(union_blocks, start=1)]
        else:
            super()._parse()
