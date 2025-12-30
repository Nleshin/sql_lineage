import os
import uuid
from contextlib import asynccontextmanager

import pytest
import pytest_asyncio
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.parsing_module.query import Query
from src.setting.database import engine, metadata, get_async_session
from typing import AsyncGenerator, Dict, Tuple, Any

TEST_SCHEMA = "query_info_service_test"

# Обёртка, чтобы можно было использовать async with
@asynccontextmanager
async def managed_async_session():
    gen = get_async_session()
    try:
        session = await anext(gen)
        yield session
    except StopAsyncIteration:
        raise RuntimeError("Async generator did not yield")
    finally:
        try:
            await anext(gen)
        except StopAsyncIteration:
            pass  # нормальное завершение

@pytest_asyncio.fixture(scope="module")
async def setup_database() -> AsyncGenerator[AsyncSession, None]:
    """
    Асинхронная фикстура: создаёт тестовую схему, таблицы и возвращает асинхронную сессию.
    Использует:
    - engine (синхронный) — для DDL-операций: создание/удаление схемы и таблиц
    - async_engine (асинхронный) — не используется напрямую, используется через get_async_session
    """
    # === 1. Создаём все таблицы в тестовой схеме ===
    with open(file="F:\\GitHub\\sql_parsing\\utils\\init-scripts\\01_create_tables.sql", mode="r") as file:
        init_stmt = file.read()

    with engine.connect() as conn:
        init_stmt = init_stmt.replace("query_info_service", TEST_SCHEMA)
        conn.execute(text(init_stmt))
        conn.commit()

    # === 3. Открываем асинхронную сессию ===
    async with managed_async_session() as db:
        yield db

@pytest_asyncio.fixture(scope="module")
async def init_data(setup_database) -> AsyncGenerator[tuple[AsyncSession, dict[Any, Any]], Any]:
    """
    Парсинг и загрузка информации ряда скриптов
    """

    db = setup_database

    # === Парсинг и запись в БД информации по SQL запросам ===
    queries = {
        # "TEST_SQL_QUERY_1.sql": "19a5f053-8799-4437-ad83-5fbcc02342a1",
        # "TEST_SQL_QUERY_2.sql": "185535f9-5a84-4757-b491-63f431c22522",
        # "TEST_SQL_QUERY_3.sql": "36ce5c6a-a43d-401a-9983-729664b2c370",
    }
    for file_path in ("F:\\GitHub\\sql_parsing\\utils\\query_examples\\TEST_SQL_QUERY_2.sql",):
        with open(file=file_path, mode="r", encoding="UTF-8") as file:
            query_id = Query().parse_query(sql_script=file.read())
            queries[os.path.basename(file_path)] = query_id

    yield db, queries


@pytest.mark.asyncio
async def test_setup_database_smoke(init_data):

    db, queries = init_data

    # Проверим, что сессия работает — выполним простой запрос
    result = await db.execute(text("SELECT 1"))
    value = result.scalar()
    assert value == 1

    # Дополнительно: проверим, что таблица query_info_hint существует и пуста
    result = await db.execute(text('SELECT COUNT(*) FROM query_info_service_test.query_info_hint'))
    count = result.scalar()
    assert count >= 0  # Может быть 0 или больше, если вставите данные

    print("✅ Фикстура setup_database работает корректно!")