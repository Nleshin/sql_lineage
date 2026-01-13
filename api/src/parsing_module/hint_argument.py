import uuid
from dataclasses import dataclass

import sqlglot
from typing_extensions import Union

from . import model
from .sql_object import SqlObject


@dataclass(frozen=True)
class ValueForDatabaseWriteHintArgument:
    argument_position: int
    argument_value: str
    hint_id: uuid.UUID
    query_id: uuid.UUID


class HintArgument(SqlObject):
    _database_table = model.query_info_hint_argument

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 argument_position: int,
                 argument_value: Union[sqlglot.expressions.Var, str],
                 hint_id: uuid.UUID
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.argument_position = argument_position
        self.argument_value = argument_value.this if isinstance(argument_value, sqlglot.expressions.Var) else argument_value
        self.argument_value = self.argument_value.upper()
        self.hint_id = hint_id

        self._parse()

    def _parse(self):
        self._insert_to_database(table_content=ValueForDatabaseWriteHintArgument(argument_position=self.argument_position,
                                                                                 argument_value=self.argument_value,
                                                                                 hint_id=self.hint_id,
                                                                                 query_id=self.query_id,
                                                                                 ))
