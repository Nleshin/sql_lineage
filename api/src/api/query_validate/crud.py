import uuid

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from typing_extensions import Optional, List

from . import schema


async def get_target_table_columns(target_table_owner: Optional[str],
                                   target_table_name: str,
                                   session: AsyncSession,
                                   ) -> List[schema.TargetTableColumns]:
    """
    Получение колонок таблицы таргета
    :param target_table_owner: Схема таблицы
    :param target_table_name: Наименование таблицы
    :param session: Сессия в БД.
    :return: Список колонок
    """
    stmt_raw: str = """
        select
        column_name, nullable
        from all_tab_columns
        where owner = '{target_table_owner}' and table_name = '{target_table_name}'
    """.format(target_table_owner=target_table_owner, target_table_name=target_table_name)

    result = await session.execute(statement=text(stmt_raw))

    return result.mappings().all()


async def validate_repeated_tables(query_id: uuid.UUID,
                                   table_uses_number_more_than: int,
                                   session: AsyncSession,
                                   ) -> Optional[List[schema.ValidateRepeatedTablesFromDatabase]]:
    """
    Проверка на наличие более 3 обращение к одной и той же таблице.
    :param query_id: ID запроса.
    :param table_uses_number_more_than: Количество обращений к одной и той же таблице. По умолчанию - 3.
    :param session: Сессия в БД.
    :return: Информация о наличии более 3 обращений к одной и той же таблице
    """
    stmt_raw: str = """
    select
    qio.object_owner as table_owner,
    qio.object_name as table_name,
    count(qij.object_id) as count_repeated_within_query
    from query_info_service.query_info_join qij
    join query_info_service.query_info_object qio
        on qij.object_id = qio.id and qio.object_type = 'TABLE'
    where qij.query_id = '{query_id}' and qio.object_name != 'DUAL'
    group by qij.object_id, qio.object_owner, qio.object_name
    having count(object_id) > {table_uses_number_more_than};
    """.format(query_id=query_id, table_uses_number_more_than=table_uses_number_more_than)

    result = await session.execute(statement=text(stmt_raw))

    return result.mappings().all()


async def validate_hint_parallel(query_id: uuid.UUID,
                                 parallel_number_more_than: int,
                                 session: AsyncSession,
                                 ) -> Optional[List[schema.ValidateHintParallelFromDatabase]]:
    """
    Проверка наличия хинтов PARALLEL, в которых количество потоков превышает определенное значение (параметр parallel_number).
    :param query_id: ID запроса.
    :param parallel_number_more_than: Количество параллелей - по умолчанию 8.
    :param session: Сессия в БД.
    :return: Информация о наличии хинтов PARALLEL, в которых количество потоков превышает определенное значение (параметр parallel_number)
    """

    stmt_raw: str = """
    with hint_parallel as materialized(
        select
        qih.hint_name,
        qiha.argument_value,
        qih.parent_object_id,
        qih.parent_subquery_id,
        qih.parent_union_id
        from query_info_service.query_info_hint qih
        join query_info_service.query_info_hint_argument qiha
            on qih.id = qiha.hint_id
        where qih.query_id = '{query_id}' and qih.hint_name = 'PARALLEL'
        )
    select
    case
        when hp.parent_object_id is not null then qio.object_type
        when hp.parent_subquery_id is not null then 'SUBQUERY'
        else 'UNION'
    end as block_type,
    case
        when hp.parent_object_id is not null then qio.object_name
        when hp.parent_subquery_id is not null then qij.join_alias
        else null
    end as block_alias,
    hp.argument_value as parallel_number
    from hint_parallel hp
    left join query_info_service.query_info_object qio
        on hp.parent_object_id = qio.id
    left join query_info_service.query_info_subquery qis
        on hp.parent_subquery_id = qis.id
    left join query_info_service.query_info_join qij
        on qij.subquery_id = qis.id
    where hp.argument_value::int > {parallel_number_more_than};
    """.format(query_id=query_id, parallel_number_more_than=parallel_number_more_than)

    result = await session.execute(statement=text(stmt_raw))

    return result.mappings().all()
