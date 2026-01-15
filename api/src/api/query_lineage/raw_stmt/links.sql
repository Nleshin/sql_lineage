-- Информация о связях блока - как строятся колонки данного объекта
with block_detail_info as (
	select
		qic.position,
		case
			when qic.column_id is not null then qicol.column_name
			when qic.expression_id is not null and qie.expression_type = 'ALIAS' then qie.expression_value
			else 'КОЛОНКА_БЕЗ_НАЗВАНИЯ_' || qic.position
		end as column_name,
		coalesce(coalesce(qicol.object_id, qicol.subquery_id), coalesce(qicol2.object_id, qicol2.subquery_id)) as object_id,
		coalesce(qic.column_id, qie.column_id) as column_id,
		qie.raw_text as expression
	from query_info_service.query_info_clause qic
	left join query_info_service.query_info_column qicol
		on qicol.id = qic.column_id
	left join query_info_service.query_info_expression qie
		on qie.id = qic.expression_id
		or (qie.expression_id = qic.expression_id and qie.column_id is not null)
	left join query_info_service.query_info_column qicol2
		on qicol2.id = qie.column_id
	where ('{block_id}' = qic.parent_object_id 
			or '{block_id}' = qic.parent_subquery_id 
			or '{block_id}' = qic.parent_union_id) 
		and qic.clause = 'SELECT'
	order by qic.position
),
column_names_and_expressions as (
	select
		position,
		first_value(column_name) over (partition by position order by column_name) as column_name,
		object_id,
		column_id,
		first_value(expression) over (partition by position order by length(expression) desc) as expression
	from block_detail_info
	group by position, column_name, object_id, column_id, expression
)
select
	cnae.position,
	cnae.column_name,
	qicol.id as column_id,
	json_agg(distinct jsonb_build_object(
						'object_id', cnae.object_id,
						'column_id', cnae.column_id
					)) FILTER (WHERE cnae.object_id is not null) as source_columns_info,
	cnae.expression
from column_names_and_expressions cnae
left join query_info_service.query_info_column qicol
	on (qicol.union_id = '{block_id}'
		or qicol.object_id = '{block_id}'
		or qicol.subquery_id = '{block_id}')
	and qicol.column_name = cnae.column_name
group by cnae.position, qicol.id, cnae.column_name, cnae.expression
order by position