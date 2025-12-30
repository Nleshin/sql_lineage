import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session
from typing_extensions import Literal, Optional

from src.api.query_validate import schema, crud
from src.api.query_info import crud as query_info_crud
from src.setting import database
from src.setting.schema import Status

query_validate_router = APIRouter(
    prefix="/query_validate",
    tags=["QueryValidate"],
)

SUCCESS_DETAIL = "Ошибок не обнаружено!"


@query_validate_router.get("/query_columns/{query_id}",
                           response_model=schema.ValidateQueryColumnsResponse,
                           description="""
    **Проверка выходных колонок запроса на соответствие колонкам переданной таблицы таргета.**
    
    :param query_id: ID запроса.
    :param target_table_database: Наименование БД, в которой лежит таблица таргета.
    :param target_table_owner: Схема таблицы таргета.
    :param target_table_name: Наименование таблицы таргета.
    :param userbox_name: Наименование юзербокса.
    
    :return Информация о проведённой проверке.
    """)
async def validate_query_columns(query_id: uuid.UUID,
                                 target_table_database: Literal["DWHPROD", "DWHPREPROD"],
                                 target_table_name: str,
                                 target_table_owner: Optional[str] = None,
                                 userbox_name: Optional[str] = None,
                                 session: Session = Depends(database.get_async_session),
                                 ):
    if userbox_name and target_table_owner:
        raise HTTPException(status_code=400, detail=f"Ошибка: Переданы оба параметра (\"target_table_owner\" и \"userbox_name\"). Передать необходимо что-то одно!")

    try:
        status = Status.SUCCESS_STATUS
        detail = SUCCESS_DETAIL
        query_columns = await query_info_crud.get_columns(query_id=query_id, session=session)
        if any(query_column == "*" for query_column in query_columns):
            status = Status.ERROR_STATUS
            detail = "Ошибка: Вместо перечисления выходных колонок запроса указана \"*\" !"
            return schema.ValidateQueryColumnsResponse(data=schema.ValidateQueryColumns(query_columns=query_columns),
                                                       status=status,
                                                       detail=detail, )
        else:
            oracle_session = await database.get_async_oracle_session(database_name=target_table_database,
                                                                     userbox_name=userbox_name).__anext__()

            target_table_owner = userbox_name if userbox_name else target_table_owner
            target_table_columns = await crud.get_target_table_columns(
                target_table_owner=userbox_name if userbox_name else target_table_owner,
                target_table_name=target_table_name,
                session=oracle_session,
            )
            errors = []

            print(target_table_columns)

            # Проверка - колонка есть в таблице, но нет в запросе
            if len(query_columns) < len(target_table_columns):
                status = Status.WARNING_STATUS
                for target_table_column in target_table_columns:
                    if target_table_column["column_name"] not in query_columns:
                        not_null_message: str = ""
                        if target_table_column["nullable"] == "N":
                            status = Status.ERROR_STATUS
                            not_null_message = "(обязательная к заполнению - NOT NULL) "

                        errors.append(
                            f"Колонка {target_table_column['column_name']} {not_null_message}существует в таблице {target_table_owner}.{target_table_name}, но не определена в запросе!")

            # Проверка - запрос возвращает больше колонок, чем существует в таблице
            if len(query_columns) > len(target_table_columns):
                status = Status.ERROR_STATUS
                errors.append(
                    f"Запрос возвращает больше колонок, чем существует в таблице {target_table_owner}.{target_table_name}")

            # Проверка - колонка есть в запросе, но нет в таблице
            target_table_columns = [target_table_column["column_name"] for target_table_column in target_table_columns]
            for query_column in query_columns:
                if query_column not in target_table_columns:
                    errors.append(
                        f"Колонка {query_column} определена в запросе, но она не существует в таблице {target_table_owner}.{target_table_name}")
                    status = Status.ERROR_STATUS

            if len(errors) != 0:
                detail = f"Ошибки:"
                for index, error in enumerate(errors, start=1):
                    detail += f"\n{index}. {error}"

            return schema.ValidateQueryColumnsResponse(data=schema.ValidateQueryColumns(query_columns=query_columns,
                                                                                        target_table_columns=target_table_columns),
                                                       status=status,
                                                       detail=detail,
                                                       )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Не удалось выполнить проверку! Ошибка: {e}")

    # response = await crud.validate_query_columns(
    #     query_id=query_id,
    #     target_table_database=target_table_database,
    #     target_table_owner=target_table_owner,
    #     target_table_name=target_table_name,
    #     userbox_name=userbox_name,
    #     session=session,
    # )


@query_validate_router.get("/count_repeated_tables/{query_id}",
                           response_model=schema.ValidateRepeatedTables,
                           description="""
    **Проверка на наличие более N количества обращений (параметр table_uses_number_more_than) к одной и той же таблице.**
    
    :param query_id: ID запроса.
    :param table_uses_number_more_than: Количество обращений к одной и той же таблице. По умолчанию - 3.
    
    :return: Информация о наличии более N количества обращений (параметр table_uses_number_more_than)  к одной и той же таблице
    """)
async def validate_repeated_tables(query_id: uuid.UUID,
                                   table_uses_number_more_than: int = 3,
                                   session: AsyncSession = Depends(database.get_async_session),
                                   ):
    if table_uses_number_more_than < 2:
        raise HTTPException(status_code=400, detail=f"Не удалось выполнить проверку! Ошибка: Значение параметра table_uses_number должно быть равно или больше 2!")
    try:
        repeated_tables = await crud.validate_repeated_tables(query_id=query_id,
                                                              table_uses_number_more_than=table_uses_number_more_than,
                                                              session=session, )
        status = Status.SUCCESS_STATUS
        detail = SUCCESS_DETAIL
        if repeated_tables:
            status = Status.ERROR_STATUS
            detail = f"Ошибка: В рамках всего запроса обнаружено более {table_uses_number_more_than} обращений к одной и той же таблице!"
        return schema.ValidateRepeatedTables(data=repeated_tables,
                                             status=status,
                                             detail=detail, )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Не удалось выполнить проверку! Ошибка: {e}")


@query_validate_router.get("/validate_hint_parallel/{query_id}",
                           response_model=schema.ValidateHintParallel,
                           description="""
    **Проверка наличия хинтов PARALLEL, в которых количество потоков превышает определенное значение (параметр parallel_number_more_than).**
    
    :param query_id: ID запроса.
    :param parallel_number_more_than: Количество параллелей - по умолчанию 8.
    
    :return: Информация о наличии хинтов PARALLEL, в которых количество потоков превышает определенное значение (параметр parallel_number_more_than)
    """)
async def validate_hint_parallel(query_id: uuid.UUID,
                                 parallel_number_more_than: int = 8,
                                 session: AsyncSession = Depends(database.get_async_session),
                                 ):
    try:
        hints_parallel = await crud.validate_hint_parallel(query_id=query_id,
                                                           parallel_number_more_than=parallel_number_more_than,
                                                           session=session, )
        status = Status.SUCCESS_STATUS
        detail = SUCCESS_DETAIL
        if hints_parallel:
            status = Status.ERROR_STATUS
            detail = f"Ошибка: В запросе обнаружены хинты PARALLEL, в которых количество потоков превышает значение {parallel_number_more_than}!"
        return schema.ValidateHintParallel(data=hints_parallel,
                                           status=status,
                                           detail=detail, )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Не удалось выполнить проверку! Ошибка: {e}")
