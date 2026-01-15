from fastapi import APIRouter, HTTPException
from fastapi.params import Depends

from src.setting.schema import Status
from src.api.parsing.schema import ParseSQLScriptRequest, ParseSQLScriptResponse
from src.parsing_module.query import Query

parsing_router = APIRouter(
    prefix="/parsing",
    tags=["Parsing"]
)


@parsing_router.post("/parse", description="""
    **Парсинг SQL скрипта**
    
    :param sql_script: SQL скрипт, который нужно распарсить.
    :param query_id: ID запроса в формате UUID. Необязательный. Если не передать - сгенерируется автоматически.
    
    :return ID запроса в БД. Сообщение об успехе/ошибке.
    """, response_model=ParseSQLScriptResponse)
def parse(sql_info: ParseSQLScriptRequest):
    # try:
        query_id = Query(query_id=sql_info.query_id).parse_query(sql_script=sql_info.sql_script)
        return ParseSQLScriptResponse(query_id=query_id, 
                                      status=Status.SUCCESS_STATUS,
                                      detail=f"Парсинг скрипта успешно завершён. Найти информацию вы можете в БД по ID={query_id}")
    # except Exception as e:
        # raise HTTPException(status_code=400, detail=f"Ошибка при парсинге переданного SQL скрипта. Ошибка: {e}")

