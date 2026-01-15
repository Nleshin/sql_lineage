CREATE SCHEMA IF NOT EXISTS query_info_service;

TRUNCATE TABLE query_info_service.query_info CASCADE;
TRUNCATE TABLE query_info_service.query_info_object CASCADE;
TRUNCATE TABLE query_info_service.query_info_subquery CASCADE;
TRUNCATE TABLE query_info_service.query_info_union CASCADE;
TRUNCATE TABLE query_info_service.query_info_join CASCADE;
TRUNCATE TABLE query_info_service.query_info_column CASCADE;
TRUNCATE TABLE query_info_service.query_info_expression CASCADE;
TRUNCATE TABLE query_info_service.query_info_clause CASCADE;
TRUNCATE TABLE query_info_service.query_info_hint CASCADE;
TRUNCATE TABLE query_info_service.query_info_hint_argument CASCADE;
TRUNCATE TABLE query_info_service.query_info_pivot CASCADE;
TRUNCATE TABLE query_info_service.query_info_unpivot CASCADE;
TRUNCATE TABLE query_info_service.query_info_unpivot_column CASCADE; 

DROP TABLE IF EXISTS query_info_service.query_info CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_object CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_subquery CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_union CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_join CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_column CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_expression CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_clause CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_hint CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_hint_argument CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_pivot CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_unpivot CASCADE;
DROP TABLE IF EXISTS query_info_service.query_info_unpivot_column CASCADE;

CREATE TABLE query_info_service.query_info (
	id uuid NOT NULL,
	query_sql text NULL,
	query_tree text NULL,
	processed_dt timestamp NULL DEFAULT now(),
	CONSTRAINT query_info_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_clause (
	id uuid NOT NULL,
	clause varchar(50) NOT NULL,
	"position" int4 NOT NULL,
	column_id uuid NULL,
	join_id uuid NULL,
	expression_id uuid NULL,
	parent_object_id uuid NULL,
	parent_union_id uuid NULL,
	parent_subquery_id uuid NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_clause_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_column (
	id uuid NOT NULL,
	column_name varchar(200) NOT NULL,
	object_id uuid NULL,
	subquery_id uuid NULL,
	union_id uuid NULL,
	pivot_id uuid NULL,
	unpivot_id uuid NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_column_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_expression (
	id uuid NOT NULL,
	expression_type varchar(50) NOT NULL,
	is_not bool NOT NULL,
	raw_text text NOT NULL,
	parent_id uuid NULL,
	column_id uuid NULL,
	join_id uuid NULL,
	subquery_id uuid NULL,
	expression_value text NULL,
	expression_id uuid NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_expression_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_hint (
	id uuid NOT NULL,
	hint_name varchar(200) NOT NULL,
	parent_object_id uuid NULL,
	parent_union_id uuid NULL,
	parent_subquery_id uuid NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_hint_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_hint_argument (
	id uuid NOT NULL,
	argument_position int4 NOT NULL,
	argument_value varchar(200) NOT NULL,
	hint_id uuid NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_hint_argument_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_join (
	id uuid NOT NULL,
	join_position int4 NOT NULL,
	join_type varchar(100) NOT NULL,
	join_alias varchar(100) NULL,
	expression_id uuid NULL,
	object_id uuid NULL,
	subquery_id uuid NULL,
	parent_object_id uuid NULL,
	parent_union_id uuid NULL,
	parent_subquery_id uuid NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_join_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_object (
	id uuid NOT NULL,
	object_type varchar(50) NOT NULL,
	object_owner varchar(50) NULL,
	object_name varchar(100) NULL,
	database_link varchar(100) NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_table_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_pivot (
	id uuid NOT NULL,
	pivot_position int4 NOT NULL,
	aggregation_expression_id uuid NOT NULL,
	rotation_column_id uuid NOT NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_pivot_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_subquery (
	id uuid NOT NULL,
	raw_text text NOT NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_subquery_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_union (
	id uuid NOT NULL,
	union_position int4 NOT NULL,
	raw_text text NOT NULL,
	parent_object_id uuid NULL,
	parent_subquery_id uuid NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_union_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_unpivot (
	id uuid NOT NULL,
	unpivot_position int4 NOT NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_unpivot_pk PRIMARY KEY (id)
);

CREATE TABLE query_info_service.query_info_unpivot_column (
	id uuid NOT NULL,
	unpivot_id uuid NOT NULL,
	unpivot_column_position int4 NOT NULL,
	column_id uuid NULL,
	expression_id uuid NULL,
	query_id uuid NOT NULL,
	CONSTRAINT query_info_unpivot_column_pk PRIMARY KEY (id)
);

ALTER TABLE query_info_service.query_info_clause ADD CONSTRAINT query_info_expression_fk_id FOREIGN KEY (expression_id) REFERENCES query_info_service.query_info_expression(id);
ALTER TABLE query_info_service.query_info_clause ADD CONSTRAINT query_info_join_fk_id FOREIGN KEY (join_id) REFERENCES query_info_service.query_info_join(id);
ALTER TABLE query_info_service.query_info_clause ADD CONSTRAINT query_info_parent_subquery_fk_id FOREIGN KEY (parent_subquery_id) REFERENCES query_info_service.query_info_subquery(id);
ALTER TABLE query_info_service.query_info_clause ADD CONSTRAINT query_info_parent_union_fk_id FOREIGN KEY (parent_union_id) REFERENCES query_info_service.query_info_union(id);
ALTER TABLE query_info_service.query_info_clause ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_column ADD CONSTRAINT query_info_object_fk_id FOREIGN KEY (object_id) REFERENCES query_info_service.query_info_object(id);
ALTER TABLE query_info_service.query_info_column ADD CONSTRAINT query_info_subquery_fk_id FOREIGN KEY (subquery_id) REFERENCES query_info_service.query_info_subquery(id);
ALTER TABLE query_info_service.query_info_column ADD CONSTRAINT query_info_union_fk_id FOREIGN KEY (union_id) REFERENCES query_info_service.query_info_union(id);
ALTER TABLE query_info_service.query_info_column ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_expression ADD CONSTRAINT query_info_expression_fk_id FOREIGN KEY (parent_id) REFERENCES query_info_service.query_info_expression(id);
ALTER TABLE query_info_service.query_info_expression ADD CONSTRAINT query_info_subquery_fk_id FOREIGN KEY (subquery_id) REFERENCES query_info_service.query_info_subquery(id);
ALTER TABLE query_info_service.query_info_expression ADD CONSTRAINT query_info_expression_fk_id_2 FOREIGN KEY (expression_id) REFERENCES query_info_service.query_info_expression(id);
ALTER TABLE query_info_service.query_info_expression ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_hint ADD CONSTRAINT query_info_parent_subquery_fk_id FOREIGN KEY (parent_subquery_id) REFERENCES query_info_service.query_info_subquery(id);
ALTER TABLE query_info_service.query_info_hint ADD CONSTRAINT query_info_parent_union_fk_id FOREIGN KEY (parent_union_id) REFERENCES query_info_service.query_info_union(id);
ALTER TABLE query_info_service.query_info_hint ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_hint_argument ADD CONSTRAINT query_info_hint_argument_fk FOREIGN KEY (hint_id) REFERENCES query_info_service.query_info_hint(id);
ALTER TABLE query_info_service.query_info_hint_argument ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_join ADD CONSTRAINT query_info_expression_fk_id FOREIGN KEY (expression_id) REFERENCES query_info_service.query_info_expression(id);
ALTER TABLE query_info_service.query_info_join ADD CONSTRAINT query_info_parent_subquery_fk_id FOREIGN KEY (parent_subquery_id) REFERENCES query_info_service.query_info_subquery(id);
ALTER TABLE query_info_service.query_info_join ADD CONSTRAINT query_info_parent_union_fk_id FOREIGN KEY (parent_union_id) REFERENCES query_info_service.query_info_union(id);
ALTER TABLE query_info_service.query_info_join ADD CONSTRAINT query_info_subquery_fk_id FOREIGN KEY (subquery_id) REFERENCES query_info_service.query_info_subquery(id);
ALTER TABLE query_info_service.query_info_join ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_object ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_subquery ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_pivot ADD CONSTRAINT query_info_column_fk_id FOREIGN KEY (rotation_column_id) REFERENCES query_info_service.query_info_column(id);
ALTER TABLE query_info_service.query_info_pivot ADD CONSTRAINT query_info_expression_fk_id FOREIGN KEY (aggregation_expression_id) REFERENCES query_info_service.query_info_expression(id);
ALTER TABLE query_info_service.query_info_pivot ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_union ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);
ALTER TABLE query_info_service.query_info_union ADD CONSTRAINT query_info_parent_subquery_id FOREIGN KEY (parent_subquery_id) REFERENCES query_info_service.query_info_subquery(id);
ALTER TABLE query_info_service.query_info_union ADD CONSTRAINT query_info_parent_object_id FOREIGN KEY (parent_object_id) REFERENCES query_info_service.query_info_object(id);
ALTER TABLE query_info_service.query_info_unpivot_column ADD CONSTRAINT query_info_column_fk_id FOREIGN KEY (column_id) REFERENCES query_info_service.query_info_column(id);
ALTER TABLE query_info_service.query_info_unpivot_column ADD CONSTRAINT query_info_expression_fk_id FOREIGN KEY (expression_id) REFERENCES query_info_service.query_info_expression(id);
ALTER TABLE query_info_service.query_info_unpivot_column ADD CONSTRAINT query_info_fk FOREIGN KEY (query_id) REFERENCES query_info_service.query_info(id);