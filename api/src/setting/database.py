from sqlalchemy import create_engine
from sqlalchemy import MetaData
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
from typing import NamedTuple
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from typing_extensions import Optional

Base = declarative_base()
metadata = MetaData()

DB_HOST = "localhost"
# DB_HOST = "sql_parsing_postgresql"
DB_PORT = 5432
DB_USER = "sql_parsing"
DB_PASS = "sql_parsing"
DB_NAME = "sql_parsing"


class DbConnection(NamedTuple):
    host: str
    port: int
    database: str
    user: str
    password: str


DATABASE_CONNECTION = DbConnection(
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    user=DB_USER,
    password=DB_PASS
)

engine = create_engine(
    f"postgresql://{DATABASE_CONNECTION.user}:{DATABASE_CONNECTION.password}@{DATABASE_CONNECTION.host}:{DATABASE_CONNECTION.port}/{DATABASE_CONNECTION.database}")
async_engine = create_async_engine(
    f"postgresql+asyncpg://{DATABASE_CONNECTION.user}:{DATABASE_CONNECTION.password}@{DATABASE_CONNECTION.host}:{DATABASE_CONNECTION.port}/{DATABASE_CONNECTION.database}")


def get_session() -> Session:
    """
    Получение сессии для взаимодействия с БД
    """

    # session = sessionmaker(bind=engine)()
    # connect = engine.connect()
    # if connection_options:
    #     connect.execution_options(**connection_options)
    return sessionmaker(bind=engine)()


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Получение сессии для взаимодействия с БД
    """
    async_session_maker = sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session_maker() as session:
        yield session


async def get_async_oracle_session(database_name: str,
                                   userbox_name: Optional[str] = None,
                                   ) -> AsyncGenerator[AsyncSession, None]:
    """
    Получение сессии для взаимодействия с БД
    """
    DIALECT = 'oracle'
    SQL_DRIVER = 'oracledb'
    USERNAME = 'test_user'  # enter your username
    if userbox_name:
        USERNAME += f"[{userbox_name}]"
    PASSWORD = 'test_user'  # enter your password
    HOST = 'localhost'  # enter the oracle db host url
    PORT = 1521  # enter the oracle port number
    SERVICE = database_name  # enter the oracle db service name
    ENGINE_PATH_WIN_AUTH = DIALECT + '+' + SQL_DRIVER + '://' + USERNAME + ':' + PASSWORD + '@' + HOST + ':' + str(
        PORT) + '/?service_name=' + SERVICE
    oracle_engine = create_async_engine(ENGINE_PATH_WIN_AUTH)
    async_session_maker = sessionmaker(oracle_engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            session.close()
