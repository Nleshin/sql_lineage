from __future__ import annotations

import uuid

from pydantic import BaseModel
from typing_extensions import Optional, List, Literal

from src.setting.schema import ValidateCommonResponse


class HintResponse(BaseModel):
    block_alias: Optional[str] = None
    block_type: str
    hint_name: str
    hint_arguments: Optional[List[str]] = None


class HintsResponse(ValidateCommonResponse):
    data: List[HintResponse]


class ColumnsResponse(ValidateCommonResponse):
    data: List[str]


class ConditionResponse(BaseModel):
    expression: str
    expression_type: str
    is_not_expression_type: bool
    children: Optional[List[ConditionResponse]] = None


class JoinResponse(BaseModel):
    object_owner: Optional[str] = None
    object_name: Optional[str] = None
    object_type: Optional[str]
    join_alias: Optional[str] = None
    join_position: int
    join_type: Literal["FROM", "JOIN", "INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL JOIN", "FULL OUTER JOIN"]
    join_condition: Optional[ConditionResponse] = None


class JoinsResponseFromDatabase(BaseModel):
    block_id: uuid.UUID
    block_type: str
    block_alias: Optional[str] = None
    joins_info: List[JoinResponse]


class JoinsResponse(ValidateCommonResponse):
    data: List[JoinsResponseFromDatabase]


class WhereFiltersResponseFromDatabase(BaseModel):
    block_id: uuid.UUID
    block_type: str
    block_alias: Optional[str] = None
    where_condition: Optional[ConditionResponse] = None


class WhereFiltersResponse(ValidateCommonResponse):
    data: List[WhereFiltersResponseFromDatabase]
