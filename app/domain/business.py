from pydantic import BaseModel


class BusinessHours(BaseModel):
    day: str
    opens: str
    closes: str


class BusinessInformation(BaseModel):
    name: str
    description: str
    address: str
    phone: str
    email: str
    hours: list[BusinessHours]
    services: list[str]
    policies: list[str]
    appointment_duration_minutes: int


class BusinessInformationResponse(BaseModel):
    information: BusinessInformation
    topic: str | None = None

