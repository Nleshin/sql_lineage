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
where qih.query_id = '43127efe-4291-4b2e-ac4e-ccfa6abe90c4' and qih.hint_name = 'PARALLEL'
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
where hp.argument_value::int > 8;