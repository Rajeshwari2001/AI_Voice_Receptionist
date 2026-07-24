from pydantic import BaseModel, ConfigDict, Field


class EscalationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: str = Field(min_length=1, max_length=500)


class EscalationResult(BaseModel):
    message: str
    callback_guidance: str

