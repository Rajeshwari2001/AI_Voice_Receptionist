from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class RealtimeSessionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    sdp: str = Field(min_length=1)
    model: str | None = Field(default=None, min_length=1)
    voice: str | None = Field(default=None, min_length=1)
    instructions: str | None = Field(default=None, max_length=4000)


class RealtimeSessionResponse(BaseModel):
    call_id: str | None = None
    sdp: str
    provider: Literal["openai_realtime"]


class RealtimeSessionConfig(BaseModel):
    type: Literal["realtime"] = "realtime"
    model: str
    output_modalities: list[Literal["audio"]] = ["audio"]
    instructions: str | None = None
    audio: dict[str, object]
    tool_choice: Literal["auto"] = "auto"
    tools: list[dict[str, Any]] = Field(default_factory=list)