import uuid

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from src.api.query_info import crud, schema
from src.setting.database import get_async_session
from src.setting.schema import Status

query_info_router = APIRouter(
    prefix="/query_info",
    tags=["QueryInfo"]
)


@query_info_router.get("/hints/{query_id}",
                       response_model=schema.HintsResponse,
                       description="""
    **Получение информации о хинтах запроса.**
    
    :param query_id: ID запроса, который ранее был распарсен.
    
    :return Информация о хинтах.
    """)
async def get_hints(query_id: uuid.UUID, session: Session = Depends(get_async_session)):
    try:
        hints = await crud.get_hints(query_id=query_id, session=session)
        return schema.HintsResponse(data=hints,
                                    status=Status.SUCCESS_STATUS,
                                    detail=f"Хинты по запросу с ID={query_id} успешно получены!", )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Не удалось получить хинты по запросу с ID={query_id}! Ошибка: {e}")


@query_info_router.get("/columns/{query_id}",
                       response_model=schema.ColumnsResponse,
                       description="""
    **Получение информации о колонках на выходе запроса в порядке их указания.**
    
    :param query_id: ID запроса, который ранее был распарсен.
    
    :return Информация о колонках в порядке их определения в запросе.
    """)
async def get_columns(query_id: uuid.UUID, session: Session = Depends(get_async_session)):
    try:
        columns = await crud.get_columns(query_id=query_id, session=session)
        return schema.ColumnsResponse(data=columns,
                                      status=Status.SUCCESS_STATUS,
                                      detail=f"Колонки по запросу с ID={query_id} успешно получены!", )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Не удалось получить колонки по запросу с ID={query_id}! Ошибка: {e}")


@query_info_router.get("/joins/{query_id}",
                       response_model=schema.JoinsResponse,
                       description="""
    **Получение информации о джоинах каждого блока запроса.**
    
    :param query_id: ID запроса, который ранее был распарсен.
    :param is_only_joins_to_table:  Флаг - выводить джоины только к таблицам. По умолчанию - False.
    :param is_joins_without_conditions:  Флаг - выводить джоины без условия соединения. По умолчанию - False.
    
    :return Информация о колонках в порядке их определения в запросе.
    """)
async def get_joins(query_id: uuid.UUID,
                    is_only_joins_to_table: bool = False,
                    is_joins_without_conditions: bool = False,
                    session: Session = Depends(get_async_session),
                    ):
    try:
        flags = {
            "is_only_joins_to_table": is_only_joins_to_table,
            "is_joins_without_conditions": is_joins_without_conditions
        }
        joins = await crud.get_joins(query_id=query_id,
                                     flags=flags,
                                     session=session,
                                     )
        return schema.JoinsResponse(data=joins,
                                    status=Status.SUCCESS_STATUS,
                                    detail=f"Джоины каждого блока по запросу с ID={query_id} успешно получены!", )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Не удалось получить колонки по запросу с ID={query_id}! Ошибка: {e}")


@query_info_router.get("/where/{query_id}",
                       response_model=schema.WhereFiltersResponse,
                       description="""
    **Получение информации о фильтрах в части WHERE каждого блока запроса.**
    
    :param query_id: ID запроса.
    
    :return: Информация о фильтрах в WHERE части каждого блока запроса.
    """)
async def get_where_filters(query_id: uuid.UUID, session: Session = Depends(get_async_session)):
    try:
        where_filters = await crud.get_where_filters(query_id=query_id, session=session)
        return schema.WhereFiltersResponse(data=where_filters,
                                           status=Status.SUCCESS_STATUS,
                                           detail=f"Фильтры оператора WHERE для каждого блока запроса с ID={query_id} успешно получены!", )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Не удалось получить колонки по запросу с ID={query_id}! Ошибка: {e}")
