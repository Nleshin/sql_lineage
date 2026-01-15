-- Информация о блоке
with block_common_info as (
	-- Запрос может быть CTE
	select
		id, 
		object_type as type, 
		object_owner as owner,
		object_name as name,
		null as raw_text
	from query_info_service.query_info_object
	where id = '{block_id}'
	-- Запрос может быть Подзапросом
	union
	select 
		id, 
		'SUBQUERY' as type,
		null as owner,
		null as name,
		raw_text
	from query_info_service.query_info_subquery
	where id = '{block_id}'
	union
	-- Запрос может быть UNION
	select 
		id, 
		'UNION' as type,
		null as owner,
		null as name,
		raw_text
	from query_info_service.query_info_union
	where id = '{block_id}'
),
unions as (
	select 
		bci.id, 
		bci.type, 
		bci.owner,
		bci.name,
		bci.raw_text,
		array_agg(qiu.id) FILTER (WHERE qiu.id IS NOT NULL) as unions
	from block_common_info bci
	left join query_info_service.query_info_union qiu
		on parent_object_id = bci.id or parent_subquery_id = bci.id
	group by bci.id, bci.type, bci.owner, bci.name, bci.raw_text
)
select 
	u.id,
	u.type,
	u.owner,
	u.name,
	u.raw_text,
	u.unions,
	json_agg(
		json_build_object(
			'column_id',qicol.id,
			'column_name',qicol.column_name
		) order by qicol.column_name 
	) as columns
from unions u
join query_info_service.query_info_column qicol
	on u.id = qicol.object_id or u.id = qicol.subquery_id or u.id = qicol.union_id
group by u.id, u.type, u.owner, u.name, u.unions, u.raw_text