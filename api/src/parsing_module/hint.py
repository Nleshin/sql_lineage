import uuid
from dataclasses import dataclass

import sqlglot
from typing_extensions import Union, Optional, List, Literal

from . import model
from .hint_argument import HintArgument
from .sql_object import SqlObject


@dataclass(frozen=True)
class ValueForDatabaseWriteHint:
    hint_name: str
    query_id: uuid.UUID
    parent_object_id: Optional[uuid.UUID] = None
    parent_union_id: Optional[uuid.UUID] = None
    parent_subquery_id: Optional[uuid.UUID] = None


class Hint(SqlObject):
    _database_table = model.query_info_hint

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 hint_name: str,
                 parent_type: Literal["CTE", "UNION", "SUBQUERY"],
                 hint_arguments: Optional[List[Union[sqlglot.expressions.Var, str]]] = None,
                 parent_object_id: Optional[uuid.UUID] = None,
                 parent_union_id: Optional[uuid.UUID] = None,
                 parent_subquery_id: Optional[uuid.UUID] = None
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.hint_name = hint_name.upper()
        self._hint_arguments_raw = hint_arguments if hint_arguments else []
        self.hint_arguments: List[HintArgument] = []
        self.parent_type = parent_type
        self.parent_object_id = parent_object_id
        self.parent_union_id = parent_union_id
        self.parent_subquery_id = parent_subquery_id

        self._parse()

    def _parse(self):
        self._insert_to_database(table_content=ValueForDatabaseWriteHint(hint_name=self.hint_name,
                                                                         parent_object_id=self.parent_object_id,
                                                                         parent_union_id=self.parent_union_id,
                                                                         parent_subquery_id=self.parent_subquery_id,
                                                                         query_id=self.query_id, ))

        for argument_position, argument_value in enumerate(self._hint_arguments_raw, start=1):
            self.hint_arguments.append(HintArgument(argument_position=argument_position,
                                                    argument_value=argument_value,
                                                    hint_id=self.id,
                                                    dialect=self.dialect,
                                                    query_id=self.query_id, ))
