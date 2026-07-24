from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_appointment_service
from app.domain.appointments import Appointment
from app.services.appointment_service import AppointmentService

router = APIRouter(prefix="/api/appointments", tags=["appointments"])

AppointmentServiceDependency = Annotated[AppointmentService, Depends(get_appointment_service)]


@router.get("", response_model=list[Appointment])
async def list_appointments(service: AppointmentServiceDependency) -> list[Appointment]:
    return await service.list_appointments()