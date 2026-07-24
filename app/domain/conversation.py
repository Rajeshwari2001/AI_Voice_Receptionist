from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ConversationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=2000)
    pending_booking: dict[str, str] | None = None


class ConversationToolEvent(BaseModel):
    name: str
    ok: bool
    result: dict[str, object] | None = None
    error: str | None = None


class ConversationResponse(BaseModel):
    reply: str
    intent: Literal[
        "business_question",
        "availability",
        "booking_details_needed",
        "booking_confirmation_requested",
        "appointment_created",
        "escalation",
        "tool_failure",
    ]
    pending_booking: dict[str, str] | None = None
    tool_events: list[ConversationToolEvent] = Field(default_factory=list)