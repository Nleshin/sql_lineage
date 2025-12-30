with possible_parent_ids as (
    select id from query_info_service.query_info_union where parent_object_id = '{query_id}'
    union
    select '{query_id}' as id
),
all_query_columns as (
    select qis.column_position, qic.column_name
    from query_info_service.query_info_select qis
    join possible_parent_ids ppi
        on qis.parent_object_id = ppi.id or qis.parent_union_id = ppi.id
    join query_info_service.query_info_column qic
        on qis.column_id = qic.id
    union
    select qis.column_position, qie.expression_value as column_name
    from query_info_service.query_info_select qis
    join possible_parent_ids ppi
        on qis.parent_object_id = ppi.id or qis.parent_union_id = ppi.id
    join query_info_service.query_info_expression qie
        on qis.expression_id = qie.id
)
select column_name
from all_query_columns
group by column_position, column_name
order by column_position