import re
import uuid
from dataclasses import dataclass
from typing import Optional, List

import sqlglot

from src.parsing_module import model
from src.parsing_module.column_registry import ColumnRegistry
from src.parsing_module.sql_object import SqlObject
from src.parsing_module.cte import CTE
from src.parsing_module.table_registry import TableRegistry
from src.setting.parsing import DEFAULT_DIALECT


@dataclass
class ValueForDatabaseWriteQuery:
    query_sql: str
    query_tree: str


class Query(SqlObject):

    def __init__(self,
                 query_id: Optional[uuid.UUID] = None,
                 dialect: Optional[str] = DEFAULT_DIALECT,
                 is_test_mode: bool = False, ):

        if not query_id:
            query_id = uuid.uuid4()
        
        super().__init__(dialect=dialect, query_id=query_id)
        self.id = query_id

        self.stmt_raw: str = ""

        self._database_table = model.query_info
        self._stmt_ast: Optional[sqlglot.Expression] = None
        self._stmt_tree: Optional[str] = None
        self._query_upper_blocks: List[CTE] = []

        SqlObject._is_test_mode = is_test_mode

    def parse_query(self, sql_script: str) -> uuid.UUID:
        self.stmt_raw = sql_script

        self._parse()

        return self.id

    def _parse(self):
        """
        Метод парсинга запроса
        """
        self._apply_sql_glot_to_sql_script()

        self._insert_to_database(table_content=ValueForDatabaseWriteQuery(query_sql=self.stmt_raw,
                                                                          query_tree=self._stmt_tree,
                                                                          ))

        # Обработка CTE
        for cte_expression in self._stmt_ast.find_all(sqlglot.expressions.CTE):
            self._query_upper_blocks.append(CTE(block_expression=cte_expression,
                                                dialect=self.dialect,
                                                query_id=self.id, ))

        # Обработка основного запроса
        self._query_upper_blocks.append(CTE(block_expression=self._stmt_ast,
                                            block_type="Основной запрос",
                                            dialect=self.dialect,
                                            query_id=self.id,
                                            ))

    def _apply_sql_glot_to_sql_script(self):
        """
        Применение пакета sql_glot к переданному запросу.
        """
        sql_script_re_processed = self._apply_regex_to_sql_script()
        self._stmt_raw_processed = sql_script_re_processed
        self._stmt_ast = sqlglot.parse_one(sql_script_re_processed, dialect=self.dialect)
        self._stmt_tree = repr(self._stmt_ast)

    def _apply_regex_to_sql_script(self) -> str:
        sql_script_re_processed = re.sub(pattern=r"( *SELECT *)--\+(.*)",
                                         repl=r"\g<1>/*+\g<2> */",
                                         string=self.stmt_raw,
                                         flags=re.MULTILINE | re.IGNORECASE,
                                         )
        return sql_script_re_processed

    def __del__(self):
        TableRegistry.reset(query_id=self.query_id)
        ColumnRegistry.reset(query_id=self.query_id)
