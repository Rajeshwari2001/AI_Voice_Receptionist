from datetime import datetime

import pytest
from pydantic import ValidationError

from app.core.errors import ConflictError, ValidationAppError
from app.domain.appointments import AppointmentCreateRequest
from app.domain.availability import AvailabilityRequest
from app.services.appointment_service import AppointmentService
from app.services.availability_service import AvailabilityService
from app.services.business_service import BusinessInformationService
from app.stores.memory import InMemoryAppointmentStore


def build_services() -> tuple[AppointmentService, AvailabilityService]:
    store = InMemoryAppointmentStore()
    availability = AvailabilityService(store)
    appointment = AppointmentService(appointment_store=store, availability_service=availability)
    return appointment, availability


async def test_business_information_is_available() -> None:
    service = BusinessInformationService()

    response = await service.get_information("hours")

    assert response.information.name == "Bright Smile Dental"
    assert response.topic == "hours"
    assert response.information.services


async def test_availability_returns_weekday_slots() -> None:
    _, availability = build_services()

    response = await availability.check_availability(AvailabilityRequest(date="2027-01-04"))

    assert response.slots
    assert response.slots[0].start_at == datetime(2027, 1, 4, 9, 0)


async def test_create_appointment_requires_confirmation() -> None:
    with pytest.raises(ValidationError):
        AppointmentCreateRequest.model_validate(
            {
                "customer_name": "Avery Patient",
                "contact_detail": "avery@example.com",
                "start_at": "2027-01-04T09:00:00",
                "service": "cleaning",
                "confirmation": "yes",
            }
        )


async def test_create_appointment_rejects_unavailable_slot() -> None:
    appointment, _ = build_services()
    request = AppointmentCreateRequest(
        customer_name="Avery Patient",
        contact_detail="avery@example.com",
        start_at=datetime(2027, 1, 2, 9, 0),
        service="cleaning",
        confirmation="confirmed",
    )

    with pytest.raises(ValidationAppError):
        await appointment.create_appointment(request)


async def test_create_appointment_rejects_duplicate_slot() -> None:
    appointment, _ = build_services()
    first = AppointmentCreateRequest(
        customer_name="Avery Patient",
        contact_detail="avery@example.com",
        start_at=datetime(2027, 1, 4, 9, 0),
        service="cleaning",
        confirmation="confirmed",
    )
    duplicate = AppointmentCreateRequest(
        customer_name="Blake Patient",
        contact_detail="blake@example.com",
        start_at=datetime(2027, 1, 4, 9, 0),
        service="exam",
        confirmation="confirmed",
    )

    created = await appointment.create_appointment(first)

    assert created.id
    with pytest.raises(ConflictError):
        await appointment.create_appointment(duplicate)