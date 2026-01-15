import uuid
from dataclasses import dataclass, field
from typing import List, Dict, Literal

import sqlglot.expressions
from typing_extensions import Optional, TYPE_CHECKING

from .column import Column
from .join import Join

if TYPE_CHECKING:
    from .pivot import Pivot
    from .unpivot import Unpivot
    from .cte import CTE
    from .union import Union


@dataclass
class ColumnFromRegistry:
    column: Column
    join: Optional[Join] = None
    pivot: Optional["Pivot"] = None
    unpivot: Optional["Unpivot"] = None

@dataclass
class ColumnRegistryByQuery:
    dialect: str
    query_id: uuid.UUID
    columns: List[Column] = field(default_factory=list)
    current_block_expression: Optional[sqlglot.expressions.Column] = None
    current_column_name: Optional[str] = None
    current_join: Optional[Join] = None
    current_joins: Optional[List[Join]] = field(default_factory=list)
    current_pivots: Optional[List["Pivot"]] = field(default_factory=list)
    current_unpivots: Optional[List["Unpivot"]] = field(default_factory=list)

    def set_block_expression(self, block_expression: sqlglot.expressions.Column):
        self.current_block_expression = block_expression
        self.current_column_name = self.current_block_expression.name.upper()

    def set_joins(self, joins: List[Join]):
        self.current_joins = joins

    def set_pivots(self, pivots: List["Pivot"]):
        self.current_pivots = pivots

    def set_unpivots(self, unpivots: List["Unpivot"]):
        self.current_unpivots = unpivots

    def get_column(self) -> ColumnFromRegistry:
        """
        Получить колонку из общего пула.
        :return: Колонка.
        """
        self._set_current_join()

        for column in self.columns:
            
            if column.column_name == self.current_column_name:
                
                if self._compare_column_objects_by_join(column=column, current_join=self.current_join):
                    return ColumnFromRegistry(column=column, join=self.current_join)
                
                for pivot in self.current_pivots:
                    if self._compare_column_objects_by_pivot(column=column, pivot=pivot):
                        return ColumnFromRegistry(column=column, pivot=pivot)
                    
                for unpivot in self.current_unpivots:
                    if self._compare_column_objects_by_unpivot(column=column, unpivot=unpivot):
                        return ColumnFromRegistry(column=column, unpivot=unpivot)
        else:
            return self._set_column()

    def _set_current_join(self):
        """
        Определяем из какого джоина доставалась колонка.
        :return: Найденный джоин, в рамках которого указывается колонка
        """
        if len(self.current_joins) == 1:
            self.current_join = self.current_joins[0]
        else:
            for exist_join in self.current_joins:

                table_alias_and_name_variants = []
                if exist_join.join_alias:
                    table_alias_and_name_variants.append(exist_join.join_alias.upper())

                if exist_join.table:
                    table_alias_and_name_variants.append(exist_join.table.table_name.upper())
                    if exist_join.table.table_owner:
                        table_alias_and_name_variants.append(
                            f"{exist_join.table.table_owner}.{exist_join.table.table_name}".upper())

                if self.current_block_expression.table.upper() in table_alias_and_name_variants:
                    self.current_join = exist_join
                    break
            else:
                self._set_join_by_count_same_column_name()

        if self.current_join is None:
            raise ValueError(
                f"Не удалось определить из какой таблицы или подзапроса достаётся колонка {self.current_block_expression.sql()}")

    def _set_join_by_count_same_column_name(self) -> Optional[Join]:
        """
        Если в запросе не указали алиас или таблицу - для колонки производится проверка на количество полей с таким именем.
        Если такое поле только одно, считаем что используется оно, иначе ошибка.
        :return: Найденный джоин, в рамках которого указывается колонка
        """

        same_column_names = [column for column in self.columns if column.column_name == self.current_column_name]
        for exist_join in self.current_joins:
            for same_column_name in same_column_names:
                if self._compare_column_objects_by_join(column=same_column_name, current_join=exist_join):
                    self.current_join = exist_join
                    break

    def _compare_column_objects_by_join(self, column: Column, current_join: Join):

        is_equal: bool = False
        for column_object, current_join_object in ((column.table, current_join.table),
                                                   (column.subquery, current_join.subquery),):

            if column_object is None or current_join_object is None:
                continue

            if column_object is current_join_object:
                is_equal = True
                break

        return is_equal
    
    def _compare_column_objects_by_unpivot(self, column: Column, unpivot: "Unpivot"):
        if column.unpivot is unpivot:
            return True
                
    def _compare_column_objects_by_pivot(self, column: Column, pivot: "Pivot"):
        if column.pivot is pivot:
            return True

    def _set_column(self) -> ColumnFromRegistry:

        column = Column(column_name=self.current_column_name,
                        table=self.current_join.table,
                        subquery=self.current_join.subquery,
                        dialect=self.dialect,
                        query_id=self.query_id, )

        self.columns.append(column)

        return ColumnFromRegistry(column=column,
                                  join=self.current_join,
                                  )

    def set_pivot_column(self, column_name: str, pivot: "Pivot") -> ColumnFromRegistry:

        column = Column(column_name=column_name,
                        pivot=pivot,
                        dialect=self.dialect,
                        query_id=self.query_id, )

        self.columns.append(column)

        return ColumnFromRegistry(column=column,
                                  pivot=pivot,
                                  )

    def set_unpivot_column(self, column_name: str, unpivot: "Unpivot") -> ColumnFromRegistry:

        column = Column(column_name=column_name,
                        unpivot=unpivot,
                        dialect=self.dialect,
                        query_id=self.query_id, )

        self.columns.append(column)

        return ColumnFromRegistry(column=column,
                                  unpivot=unpivot,
                                  )

    def set_cte_column(self, column_name: str, cte: "CTE") -> None:
        self.columns.append(Column(column_name=column_name,
                                   table=cte,
                                   dialect=self.dialect,
                                   query_id=self.query_id, ))


    def set_union_column(self, column_name: str, union: "Union") -> None:
        self.columns.append(Column(column_name=column_name,
                                   union=union,
                                   dialect=self.dialect,
                                   query_id=self.query_id, ))

    def reset_on_creation(self):
        self.current_block_expression = None
        self.current_column_name = None
        self.current_joins = []
        self.current_join = None

class ColumnRegistry:
    """
    TODO: Поиск к какой таблице принадлежит колонка путем обращения в БД, если непонятно из скрипта.
    """
    _instances: Dict[uuid.UUID, ColumnRegistryByQuery] = {}

    @classmethod
    def get(cls,
            query_id: uuid.UUID,
            dialect: str,
            block_expression: Optional[sqlglot.expressions.Column] = None,
            joins: Optional[List[Join]] = None, 
            pivots: Optional[List[Join]] = None, 
            unpivots: Optional[List[Join]] = None, ):

        if cls._instances.get(query_id) is None:
            instance = ColumnRegistryByQuery(query_id=query_id, dialect=dialect)
            cls._instances[query_id] = instance
        else:
            instance = cls._instances[query_id]
            instance.reset_on_creation()

        if block_expression:
            instance.set_block_expression(block_expression=block_expression)

        if joins:
            instance.set_joins(joins=joins)
            
        if pivots:
            instance.set_pivots(pivots=pivots)

        if unpivots:
            instance.set_unpivots(unpivots=unpivots)

        return instance

    @classmethod
    def reset(cls, query_id: uuid.UUID):
        del cls._instances[query_id]
