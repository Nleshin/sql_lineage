from __future__ import annotations

from sqlalchemy import Table, Column, TIMESTAMP, String, UUID, ForeignKey, Integer, Boolean
from sqlalchemy.sql.functions import now

from src.setting.database import metadata

query_info = Table(
    "query_info", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("query_sql", String, nullable=False),
    Column("query_tree", String, nullable=False),
    Column("processed_dt", TIMESTAMP, nullable=False, server_default=now()),
    schema="query_info_service"
)

query_info_object = Table(
    "query_info_object", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("object_type", String, nullable=False),
    Column("object_owner", String, nullable=True),
    Column("object_name", String, nullable=True),
    Column("database_link", String, nullable=True),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_subquery = Table(
    "query_info_subquery", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("raw_text", String, nullable=False,  primary_key=True),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_union = Table(
    "query_info_union", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("raw_text", String, nullable=False,  primary_key=True),
    Column("union_position", Integer, nullable=False),
    Column("parent_object_id", UUID, ForeignKey(query_info_object.c.id), nullable=True),
    Column("parent_subquery_id", UUID, ForeignKey(query_info_subquery.c.id), nullable=True),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_join = Table(
    "query_info_join", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("join_position", Integer, nullable=False),
    Column("join_type", String, nullable=False),
    Column("join_alias", String, nullable=True),
    Column("expression_id", UUID, ForeignKey("query_info_expression.id"), nullable=False),
    Column("object_id", UUID, ForeignKey(query_info_object.c.id), nullable=False),
    Column("subquery_id", UUID, ForeignKey("query_info_subquery.id"), nullable=False),
    Column("parent_object_id", UUID, ForeignKey(query_info_object.c.id), nullable=False),
    Column("parent_union_id", UUID, ForeignKey(query_info_union.c.id), nullable=False),
    Column("parent_subquery_id", UUID, ForeignKey("query_info_subquery.id"), nullable=False),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_column = Table(
    "query_info_column", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("column_name", String, nullable=False),
    Column("object_id", UUID, ForeignKey(query_info_object.c.id), nullable=True),
    Column("subquery_id", UUID, ForeignKey(query_info_subquery.c.id), nullable=True),
    Column("union_id", UUID, ForeignKey(query_info_union.c.id), nullable=True),
    Column("pivot_id", UUID, ForeignKey("query_info_pivot.id"), nullable=True),
    Column("unpivot_id", UUID, ForeignKey("query_info_unpivot.id"), nullable=True),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_expression = Table(
    "query_info_expression", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("expression_type", String, nullable=False),
    Column("is_not", Boolean, nullable=False),
    Column("raw_text", String, nullable=False,  primary_key=True),
    Column("parent_id", UUID, ForeignKey("query_info_expression.id"), nullable=True),
    Column("column_id", UUID, ForeignKey(query_info_column.c.id), nullable=True),
    Column("join_id", UUID, ForeignKey(query_info_join.c.id), nullable=True),
    Column("subquery_id", UUID, ForeignKey(query_info_subquery.c.id), nullable=True),
    Column("expression_value", String, nullable=True),
    Column("expression_id", UUID, ForeignKey("query_info_expression.id"), nullable=True),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_pivot = Table(
    "query_info_pivot", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("pivot_position", Integer, nullable=False),
    Column("aggregation_expression_id", UUID, ForeignKey(query_info_expression.c.id), nullable=False),
    Column("rotation_column_id", UUID, ForeignKey(query_info_column.c.id), nullable=False),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_unpivot = Table(
    "query_info_unpivot", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("unpivot_position", Integer, nullable=False),
    Column("value_column_id", UUID, ForeignKey(query_info_column.c.id), nullable=False),
    Column("for_column_id", UUID, ForeignKey(query_info_column.c.id), nullable=False),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_unpivot_column = Table(
    "query_info_unpivot_column", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("unpivot_id", UUID, ForeignKey(query_info_unpivot.c.id), nullable=False),
    Column("unpivot_column_position", Integer, nullable=False),
    Column("column_id", UUID, ForeignKey(query_info_column.c.id), nullable=True),
    Column("expression_id", UUID, ForeignKey(query_info_expression.c.id), nullable=True),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_select = Table(
    "query_info_select", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("column_position", Integer, nullable=False),
    Column("column_id", UUID, ForeignKey(query_info_column.c.id), nullable=False),
    Column("expression_id", UUID, ForeignKey(query_info_expression.c.id), nullable=False),
    Column("join_id", UUID, ForeignKey(query_info_join.c.id), nullable=False),
    Column("parent_object_id", UUID, ForeignKey(query_info_object.c.id), nullable=False),
    Column("parent_union_id", UUID, ForeignKey(query_info_union.c.id), nullable=False),
    Column("parent_subquery_id", UUID, ForeignKey(query_info_subquery.c.id), nullable=False),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_clause = Table(
    "query_info_clause", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("clause", String, nullable=False),
    Column("position", Integer, nullable=False,  primary_key=True),
    Column("column_id", UUID, ForeignKey(query_info_column.c.id), nullable=False),
    Column("expression_id", UUID, ForeignKey(query_info_expression.c.id), nullable=False),
    Column("join_id", UUID, ForeignKey(query_info_join.c.id), nullable=False),
    Column("parent_object_id", UUID, ForeignKey(query_info_object.c.id), nullable=False),
    Column("parent_union_id", UUID, ForeignKey(query_info_union.c.id), nullable=False),
    Column("parent_subquery_id", UUID, ForeignKey(query_info_subquery.c.id), nullable=False),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_where = Table(
    "query_info_where", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("expression_id", UUID, ForeignKey(query_info_expression.c.id), nullable=False),
    Column("parent_object_id", UUID, ForeignKey(query_info_object.c.id), nullable=False),
    Column("parent_union_id", UUID, ForeignKey(query_info_union.c.id), nullable=False),
    Column("parent_subquery_id", UUID, ForeignKey("query_info_subquery.id"), nullable=False),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_hint = Table(
    "query_info_hint", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("hint_name", String, nullable=False),
    Column("parent_object_id", UUID, ForeignKey(query_info_object.c.id), nullable=False),
    Column("parent_union_id", UUID, ForeignKey(query_info_union.c.id), nullable=False),
    Column("parent_subquery_id", UUID, ForeignKey("query_info_subquery.id"), nullable=False),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)

query_info_hint_argument = Table(
    "query_info_hint_argument", metadata,
    Column("id", UUID, nullable=False,  primary_key=True),
    Column("argument_position", Integer, nullable=False),
    Column("argument_value", String, nullable=False),
    Column("hint_id", UUID, ForeignKey(query_info_hint.c.id), nullable=False),
    Column("query_id", UUID, ForeignKey(query_info.c.id), nullable=False),
    schema="query_info_service"
)
