import uuid

from pydantic import BaseModel
from typing import Optional

from src.setting.schema import CommonResponse


class ParseSQLScriptRequest(BaseModel):
    sql_script: str
    query_id: Optional[uuid.UUID]


class ParseSQLScriptResponse(CommonResponse):
    query_id: uuid.UUID
