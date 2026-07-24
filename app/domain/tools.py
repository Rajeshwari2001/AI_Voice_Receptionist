from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ToolExecuteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    arguments: dict[str, Any] = Field(default_factory=dict)


class ToolExecuteResponse(BaseModel):
    ok: bool
    result: dict[str, Any]


class ErrorResponse(BaseModel):
    ok: bool = False
    error: str
    message: str

