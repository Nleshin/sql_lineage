import uuid
from typing import Optional, List, Literal, Dict
from uuid import UUID

from pydantic import BaseModel

from src.setting.schema import ValidateCommonResponse


class ColumnInfo(BaseModel):
    column_id: UUID
    column_name: str

class GeneralInfo(BaseModel):
    id: UUID
    type: Literal["Основной запрос", "CTE", "TABLE", "UNION", "SUBQUERY"]
    owner: Optional[str]
    name: Optional[str]
    raw_text: Optional[str]
    unions: Optional[List[UUID]]
    columns: List[ColumnInfo]

class SourceColumnInfo(BaseModel):
    column_id: UUID
    object_id: UUID

class Links(BaseModel):
    position: int
    column_name: str
    column_id: Optional[UUID]
    source_columns_info: Optional[List[SourceColumnInfo]]
    expression: Optional[str]

class BlockInfo(BaseModel):
    general_info: GeneralInfo
    links: Optional[List[Links]]

class LineageResponse(ValidateCommonResponse):
    data: Dict[uuid.UUID, BlockInfo]