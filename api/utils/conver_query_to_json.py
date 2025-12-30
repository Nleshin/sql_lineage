import json

with open(file="query_examples/TEST_SQL_QUERY_2.sql", mode="r", encoding="UTF-8") as file:
    stmt = file.read()
    print(json.dumps({"sql_script": stmt}, ensure_ascii=False))