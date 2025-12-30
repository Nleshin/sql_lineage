select
qio.object_owner as table_owner,
qio.object_name as table_name,
count(qij.object_id) as count_repeated_within_query
from query_info_service.query_info_join qij
join query_info_service.query_info_object qio
	on qij.object_id = qio.id and qio.object_type = 'TABLE'
where qij.query_id = '{query_id}'
group by qij.object_id, qio.object_owner, qio.object_name
having count(object_id) > 1;