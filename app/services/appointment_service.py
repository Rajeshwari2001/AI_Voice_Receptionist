from uuid import NAMESPACE_URL, uuid5

from app.core.errors import ConflictError, ValidationAppError
from app.domain.appointments import Appointment, AppointmentCreateRequest
from app.services.availability_service import AvailabilityService
from app.stores.protocols import AppointmentStore


class AppointmentService:
    def __init__(
        self,
        *,
        appointment_store: AppointmentStore,
        availability_service: AvailabilityService,
    ) -> None:
        self._appointment_store = appointment_store
        self._availability_service = availability_service

    async def create_appointment(self, request: AppointmentCreateRequest) -> Appointment:
        if request.confirmation != "confirmed":
            raise ValidationAppError("Appointment creation requires explicit confirmation.")

        existing = await self._appointment_store.get_by_slot(
            start_at_iso=request.start_at.isoformat()
        )
        if existing is not None:
            raise ConflictError("An appointment already exists for the requested slot.")

        if not await self._availability_service.is_available(request.start_at, request.service):
            raise ValidationAppError("The requested slot is not available.")

        appointment = Appointment(
            id=uuid5(NAMESPACE_URL, f"{request.start_at.isoformat()}:{request.contact_detail}"),
            customer_name=request.customer_name,
            contact_detail=request.contact_detail,
            start_at=request.start_at,
            service=request.service,
        )
        return await self._appointment_store.create(appointment)

    async def list_appointments(self) -> list[Appointment]:
        return await self._appointment_store.list()