from pydantic import BaseModel, Field
from typing_extensions import List, Optional, Literal

from src.setting.schema import ValidateCommonResponse, CommonResponse


class TargetTableColumns(BaseModel):
    column_name: str
    nullable: Literal["N", "Y"]


class ValidateQueryColumns(BaseModel):
    query_columns: List[str]
    target_table_columns: Optional[List[str]] = None

class ValidateQueryColumnsResponse(ValidateCommonResponse):
    data: ValidateQueryColumns


class ValidateRepeatedTablesFromDatabase(BaseModel):
    table_owner: Optional[str] = None
    table_name: str
    count_repeated_within_query: int = Field(ge=2)


class ValidateRepeatedTables(ValidateCommonResponse):
    data: Optional[List[ValidateRepeatedTablesFromDatabase]] = None


class ValidateHintParallelFromDatabase(BaseModel):
    block_alias: Optional[str] = None
    block_type: str
    parallel_number: int


class ValidateHintParallel(ValidateCommonResponse):
    data: Optional[List[ValidateHintParallelFromDatabase]] = None
