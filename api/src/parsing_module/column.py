import uuid
from dataclasses import dataclass

from typing_extensions import Optional, TYPE_CHECKING

from . import model
from .sql_object import SqlObject
from .table import Table

if TYPE_CHECKING:
    from .subquery import Subquery
    from .union import Union
    from .pivot import Pivot
    from .unpivot import Unpivot


@dataclass(frozen=True)
class ValueForDatabaseWriteColumn:
    column_name: str
    query_id: uuid.UUID
    object_id: Optional[uuid.UUID] = None
    subquery_id: Optional[uuid.UUID] = None
    union_id: Optional[uuid.UUID] = None
    pivot_id: Optional[uuid.UUID] = None
    unpivot_id: Optional[uuid.UUID] = None


class Column(SqlObject):
    _database_table = model.query_info_column

    def __init__(self,
                 dialect: str,
                 query_id: uuid.UUID,
                 column_name: str,
                 table: Optional[Table] = None,
                 subquery: Optional["Subquery"] = None,
                 union: Optional["Union"] = None,
                 pivot: Optional["Pivot"] = None,
                 unpivot: Optional["Unpivot"] = None,
                 ):
        super().__init__(dialect=dialect, query_id=query_id)

        self.column_name: str = column_name.upper()
        self.table: Optional[Table] = table
        self.subquery: Optional[Subquery] = subquery
        self.union: Optional[Union] = union
        self.pivot: Optional[Pivot] = pivot
        self.unpivot: Optional[Unpivot] = unpivot

        self._parse()

    def _parse(self):
        self._insert_to_database(table_content=ValueForDatabaseWriteColumn(column_name=self.column_name,
                                                                           query_id=self.query_id,
                                                                           object_id=self.table.id if self.table else None,
                                                                           subquery_id=self.subquery.id if self.subquery else None,
                                                                           union_id=self.union.id if self.union else None,
                                                                           pivot_id=self.pivot.id if self.pivot else None,
                                                                           unpivot_id=self.unpivot.id if self.unpivot else None,
                                                                           ))
