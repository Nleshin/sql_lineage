"""
Docstring для api.src.api.parsing.crud
query_info_object
query_info
query_info_clause
query_info_hint
query_info_join
query_info_subquery
query_info_union
"""
import uuid
from sqlalchemy import delete
from sqlalchemy.orm import Session

from src.parsing_module import model


async def delete_query_info_by_query_id(query_id: uuid.UUID, session: Session):
    """
    Каскадное удаление информации о запросе по query_id.
    Удаляет записи из всех зависимых таблиц.
    :param query_id: ID запроса.
    :param session: Сессия в БД.
    """
    # Удаление из дочерних таблиц в правильном порядке (от самых зависимых)
    tables_to_delete = [
        model.query_info_union,
        model.query_info_subquery,
        model.query_info_join,
        model.query_info_hint,
        model.query_info_clause,
        model.query_info,
        model.query_info_object,
    ]

    for table in tables_to_delete:
        stmt = delete(table).where(table.c.query_id == query_id)
        session.execute(stmt)

    session.commit()
