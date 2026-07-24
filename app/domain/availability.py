from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, Field


class AvailabilityRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    date: date
    preferred_start_time: time | None = None
    preferred_end_time: time | None = None
    service: str | None = Field(default=None, min_length=1, max_length=120)


class AvailabilitySlot(BaseModel):
    start_at: datetime
    end_at: datetime
    service: str


class AvailabilityResponse(BaseModel):
    slots: list[AvailabilitySlot]

