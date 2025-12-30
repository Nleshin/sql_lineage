import uuid

from pydantic import BaseModel

from src.setting.schema import CommonResponse


class ParseSQLScriptRequest(BaseModel):
    sql_script: str


class ParseSQLScriptResponse(CommonResponse):
    query_id: uuid.UUID
