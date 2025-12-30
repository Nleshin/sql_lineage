from enum import Enum

from pydantic import BaseModel
from typing_extensions import Literal

class Status(Enum):
    SUCCESS_STATUS = "SUCCESS"
    ERROR_STATUS = "ERROR"
    WARNING_STATUS = "WARNING"


class CommonResponse(BaseModel):
    detail: str
    status: Status


class ValidateCommonResponse(CommonResponse):
    data: dict
