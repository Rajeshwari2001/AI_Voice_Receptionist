from typing import Any

from pydantic import BaseModel

from app.domain.appointments import AppointmentCreateRequest
from app.domain.availability import AvailabilityRequest
from app.domain.business import BusinessInformationResponse
from app.domain.escalation import EscalationRequest
from app.services.appointment_service import AppointmentService
from app.services.availability_service import AvailabilityService
from app.services.business_service import BusinessInformationService
from app.services.escalation_service import EscalationService


class GetBusinessInformationInput(BaseModel):
    topic: str | None = None


class ToolHandlers:
    def __init__(
        self,
        *,
        appointment_service: AppointmentService,
        availability_service: AvailabilityService,
        business_service: BusinessInformationService,
        escalation_service: EscalationService,
    ) -> None:
        self._appointment_service = appointment_service
        self._availability_service = availability_service
        self._business_service = business_service
        self._escalation_service = escalation_service

    async def get_business_information(
        self, arguments: GetBusinessInformationInput
    ) -> BusinessInformationResponse:
        return await self._business_service.get_information(arguments.topic)

    async def check_availability(self, arguments: AvailabilityRequest) -> BaseModel:
        return await self._availability_service.check_availability(arguments)

    async def create_appointment(self, arguments: AppointmentCreateRequest) -> BaseModel:
        return await self._appointment_service.create_appointment(arguments)

    async def transfer_to_human(self, arguments: EscalationRequest) -> BaseModel:
        return await self._escalation_service.transfer_to_human(arguments)


ToolHandler = Any

