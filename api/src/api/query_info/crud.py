import uuid

from sqlalchemy import text
from typing_extensions import List, Dict
from sqlalchemy.orm import Session
from . import schema


async def get_hints(query_id: uuid.UUID, session: Session) -> List[schema.HintResponse]:
    """
    Получение хинтов из БД.
    :param query_id: ID запроса.
    :param session: Сессия в БД.
    """

    stmt_raw: str = """
    with hints as (
        select
        case
            when qih.parent_object_id is not null then qio.object_type
            when qih.parent_subquery_id is not null then 'SUBQUERY'
            else 'UNION'
        end as block_type,
        case
            when qih.parent_object_id is not null then qio.object_name
            when qih.parent_subquery_id is not null then qij.join_alias
            else null
        end as block_alias,
        qih.id as hint_id,
        qih.hint_name,
        qiha.argument_position,
        qiha.argument_value
        from query_info_service.query_info_hint qih
        left join query_info_service.query_info_hint_argument qiha
            on qih.id = qiha.hint_id
        left join query_info_service.query_info_object qio
            on qih.parent_object_id = qio.id
        left join query_info_service.query_info_subquery qis
            on qih.parent_subquery_id = qis.id
        left join query_info_service.query_info_join qij
            on qij.subquery_id = qis.id
        where qih.query_id = '{query_id}'
    )
    select
    block_type,
    block_alias,
    hint_name,
    array_agg(argument_value order by argument_position) filter (where argument_value is not null) as hint_arguments
    from hints
    group by block_type, block_alias, hint_id, hint_name
    """.format(query_id=query_id)

    result = await session.execute(text(stmt_raw))

    return result.mappings().all()


async def get_columns(query_id: uuid.UUID, session: Session) -> List[str]:
    """
    Получение информации о колонках запроса в порядке их определения в запросе.
    :param query_id: ID запроса.
    :param session: Сессия в БД.
    """

    stmt_raw: str = """
        with id_main_query as (
    	select id
    	from query_info_service.query_info_object 
    	where object_type = 'Основной запрос' 
    		and query_id = '{query_id}'
    ),
	possible_parent_ids as (
        select qiu.id 
        from query_info_service.query_info_union qiu
        join id_main_query imq
        	on qiu.parent_object_id = imq.id
        union
        select id from id_main_query
    ),
    all_query_columns as (
        select qis.position, qic.column_name
        from query_info_service.query_info_clause qis
        join possible_parent_ids ppi
            on (qis.parent_object_id = ppi.id or qis.parent_union_id = ppi.id) and qis.clause in ('SELECT', 'PIVOT', 'UNPIVOT')
        join query_info_service.query_info_column qic
            on qis.column_id = qic.id
        union
        select qis.position, qie.expression_value as column_name
        from query_info_service.query_info_clause qis
        join possible_parent_ids ppi
            on (qis.parent_object_id = ppi.id or qis.parent_union_id = ppi.id) and qis.clause in ('SELECT', 'PIVOT', 'UNPIVOT')
        join query_info_service.query_info_expression qie
            on qis.expression_id = qie.id
    )
    select upper(column_name) as column_name
    from all_query_columns
    group by position, column_name
    order by position
    """.format(query_id=query_id)

    result = await session.execute(text(stmt_raw))

    columns = []
    for column in result:
        columns.append(column[0])
    del result

    return columns


async def get_joins(query_id: uuid.UUID,
                    flags: Dict[str, bool],
                    session: Session,
                    ) -> List[schema.JoinsResponseFromDatabase]:
    """
    Получение информации о джоинах порядке их определения в запросе.
    :param query_id: ID запроса.
    :param flags: Флаги - для динамически формирующихся частей.
    :param session: Сессия в БД.
    """

    dynamically_stmt_parts = get_dinamycally_stmt_parts(method_name="get_joins", flags=flags)

    stmt_raw: str = """
    with recursive all_query_joins as (
        select 
        qij.id as join_id,
        qij.join_position, 
        qij.join_type, 
        qij.join_alias,
        qij.object_id,
        qij.subquery_id,
        qij.parent_union_id,
        qij.parent_object_id,
        qij.parent_subquery_id,
        qij.expression_id 
        from query_info_service.query_info_join qij
        {stmt_only_joins_to_table_filter}
        where qij.query_id = '{query_id}'
    ),
    {stmt_join_conditions_getting}
    full_join_info as (
        select
        case
            when aqj.parent_object_id is not null then aqj.parent_object_id
            when aqj.parent_subquery_id is not null then aqj.parent_subquery_id
            else aqj.parent_union_id
        end as block_id,
        case
            when aqj.parent_object_id is not null then pqio.object_type
            when aqj.parent_subquery_id is not null then 'SUBQUERY'
            else 'UNION'
        end as block_type,
        case
            when aqj.parent_object_id is not null then pqio.object_name
            when aqj.parent_subquery_id is not null then pqij.join_alias
            else null
        end as block_alias,
        aqj.join_position, 
        aqj.join_type, 
        aqj.join_alias,
        {stmt_join_conditions_field},
        case
            when aqj.object_id is not null then qio.object_type
            else 'SUBQUERY'
        end as object_type,
        case
            when aqj.object_id is not null then qio.object_owner
            else null
        end as object_owner,
        case
            when aqj.object_id is not null then qio.object_name
            else null
        end as object_name
        from all_query_joins aqj
        {stmt_join_conditions_join}
        left join query_info_service.query_info_object qio
            on aqj.object_id = qio.id
        left join query_info_service.query_info_subquery qis
            on aqj.subquery_id = qis.id
        left join query_info_service.query_info_object pqio
            on aqj.parent_object_id = pqio.id
        left join query_info_service.query_info_subquery pqis
            on aqj.parent_subquery_id = pqis.id
        left join all_query_joins pqij
            on pqij.subquery_id = pqis.id
        order by block_type, block_id, block_alias, join_position
    )
    select
    block_id,
    block_type,
    block_alias,
    jsonb_agg(jsonb_build_object(
            'join_position', join_position,
            'join_type', join_type,
            'join_alias', join_alias,
            'join_condition', join_condition,
            'object_type', object_type,
            'object_owner', object_owner,
            'object_name', object_name
            )) as joins_info
    from full_join_info
    group by block_id, block_type, block_alias
    """.format(query_id=query_id, **dynamically_stmt_parts)

    result = await session.execute(text(stmt_raw))

    return result.mappings().all()


async def get_where_filters(query_id: uuid.UUID, session: Session) -> List[schema.WhereFiltersResponseFromDatabase]:
    """
    Получение информации о фильтрах в части WHERE каждого блока запроса.
    :param query_id: ID запроса.
    :param session: Сессия в БД.
    :return: Информация о фильтрах в WHERE части каждого блока запроса.
    """

    stmt_raw: str = """
    with recursive all_query_where_blocks as (
        select 
        qic.id as where_id,
        qic.parent_union_id,
        qic.parent_object_id,
        qic.parent_subquery_id,
        qic.expression_id 
        from query_info_service.query_info_clause qic 
        where query_id = '{query_id}' and clause = 'WHERE'
    ),
    where_conditions as (
        select aqwb.where_id, qie.id, qie.raw_text as expression, qie.is_not as is_not_expression_type, qie.expression_type, qie.parent_id, 0 as level
        from query_info_service.query_info_expression qie
        join all_query_where_blocks aqwb 
            on qie.id = aqwb.expression_id		
        union
        select wc.where_id, qie.id, qie.raw_text as expression, qie.is_not as is_not_expression_type, qie.expression_type, qie.parent_id, level + 1 as level
        FROM query_info_service.query_info_expression qie
        JOIN where_conditions wc 
            ON wc.id = qie.parent_id
    ),
    aggregate_where_conditions as (
        SELECT jc.*, null::jsonb children
        FROM where_conditions jc
        WHERE level = (SELECT max(level) FROM where_conditions)
        UNION 
        (
          SELECT
            (branch_parent).*, 
            jsonb_strip_nulls(
              jsonb_agg(branch_child - 'parent_id' - 'level' - 'id' - 'where_id') FILTER (
                WHERE branch_child->>'parent_id' = (branch_parent).id::text
              )
            ) as children
          FROM (
            SELECT
              branch_parent,
              to_jsonb(branch_child) AS branch_child
            FROM where_conditions branch_parent
            JOIN aggregate_where_conditions branch_child 
                ON branch_child.level = branch_parent.level + 1
          ) branch
          GROUP BY branch_parent
        )
    ),
    full_where_conditions as (
        select where_id, json_build_object('expression', expression, 'is_not_expression_type', is_not_expression_type, 'expression_type', expression_type, 'children', children) as where_condition
        from aggregate_where_conditions
        where level = 0
    )
    select
        case
            when aqwb.parent_object_id is not null then aqwb.parent_object_id
            when aqwb.parent_subquery_id is not null then aqwb.parent_subquery_id
            else aqwb.parent_union_id
        end as block_id,
        case
            when aqwb.parent_object_id is not null then qio.object_type
            when aqwb.parent_subquery_id is not null then 'SUBQUERY'
            else 'UNION'
        end as block_type,
        case
            when aqwb.parent_object_id is not null then qio.object_name
            when aqwb.parent_subquery_id is not null then qij.join_alias
            else null
        end as block_alias,
        fwc.where_condition
	from all_query_where_blocks aqwb
	left join full_where_conditions fwc
		on aqwb.where_id = fwc.where_id
	left join query_info_service.query_info_object qio
	    on aqwb.parent_object_id = qio.id
	left join query_info_service.query_info_subquery qis
	    on aqwb.parent_subquery_id = qis.id
    left join query_info_service.query_info_join qij
        on qij.subquery_id = qis.id
	order by 
	block_type, 
		case
	    when aqwb.parent_object_id is not null then aqwb.parent_object_id
	    when aqwb.parent_subquery_id is not null then aqwb.parent_subquery_id
	    else aqwb.parent_union_id
	end, 
	block_alias, 
	join_position
    """.format(query_id=query_id)

    result = await session.execute(text(stmt_raw))

    return result.mappings().all()


def get_dinamycally_stmt_parts(method_name: str, flags: Dict[str, bool]):

    DYNAMICALLY_STMT_PARTS = {
        "get_joins": {

            "is_only_joins_to_table": {
                "stmt_only_joins_to_table_filter": {
                    True: "join query_info_service.query_info_object qio "
                          "on qij.object_id = qio.id and qio.object_type = 'TABLE'",
                    False: ""
                }
            },

            "is_joins_without_conditions": {
                "stmt_join_conditions_field": {
                    True: "null as join_condition",
                    False: "gfjc.join_condition"
                },
                "stmt_join_conditions_join": {
                    True: "",
                    False: "left join full_join_conditions gfjc "
                           "on aqj.join_id = gfjc.join_id"
                },
                "stmt_join_conditions_getting": {
                    True: "",
                    False: """
                    join_conditions as (
                        select aql.join_id as join_id, qie.id, qie.raw_text as expression, qie.is_not as is_not_expression_type, qie.expression_type, qie.parent_id, 0 as level
                        from query_info_service.query_info_expression qie
                        join all_query_joins aql 
                            on qie.id = aql.expression_id		
                        union
                        select c.join_id, qie.id, qie.raw_text as expression, qie.is_not as is_not_expression_type, qie.expression_type, qie.parent_id, level + 1 as level
                        FROM query_info_service.query_info_expression qie
                        JOIN join_conditions c 
                            ON c.id = qie.parent_id
                    ),
                    aggregate_join_conditions as (
                        SELECT jc.*, null::jsonb children
                        FROM join_conditions jc
                        WHERE level = (SELECT max(level) FROM join_conditions)
                        UNION 
                        (
                          SELECT
                            (branch_parent).*, 
                            jsonb_strip_nulls(
                              jsonb_agg(branch_child - 'parent_id' - 'level' - 'id' - 'join_id') FILTER (
                                WHERE branch_child->>'parent_id' = (branch_parent).id::text
                              )
                            ) as children
                          FROM (
                            SELECT
                              branch_parent,
                              to_jsonb(branch_child) AS branch_child
                            FROM join_conditions branch_parent
                            JOIN aggregate_join_conditions branch_child 
                                ON branch_child.level = branch_parent.level + 1
                          ) branch
                          GROUP BY branch_parent
                        )
                    ),
                    full_join_conditions as (
                        select join_id, json_build_object('expression', expression, 'is_not_expression_type', is_not_expression_type, 'expression_type', expression_type, 'children', children) as join_condition
                        from aggregate_join_conditions
                        where level = 0
                    ),
                    """
                },
            }
        }
    }

    dynamically_stmt_parts = dict()
    for flag_name, flag_content in DYNAMICALLY_STMT_PARTS[method_name].items():

        if_flag_active = flags[flag_name]

        for key, value in flag_content.items():
            dynamically_stmt_parts.update({key: value[if_flag_active]})

    return dynamically_stmt_parts
