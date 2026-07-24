from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class AppointmentCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_name: str = Field(min_length=1, max_length=120)
    contact_detail: EmailStr
    start_at: datetime
    service: str = Field(min_length=1, max_length=120)
    confirmation: Literal["confirmed"]

    @field_validator("customer_name", "service")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()

    @field_validator("start_at")
    @classmethod
    def use_local_wall_clock_time(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            return value
        return value.replace(tzinfo=None)


class Appointment(BaseModel):
    id: UUID
    customer_name: str
    contact_detail: EmailStr
    start_at: datetime
    service: str

