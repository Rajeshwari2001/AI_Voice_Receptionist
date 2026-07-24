import asyncio
from uuid import UUID

from app.domain.appointments import Appointment
from app.stores.protocols import AppointmentStore


class InMemoryAppointmentStore(AppointmentStore):
    """Volatile appointment storage; state resets when the backend restarts."""

    def __init__(self) -> None:
        self._appointments: dict[UUID, Appointment] = {}
        self._lock = asyncio.Lock()

    async def create(self, appointment: Appointment) -> Appointment:
        async with self._lock:
            self._appointments[appointment.id] = appointment
            return appointment

    async def list(self) -> list[Appointment]:
        async with self._lock:
            return sorted(self._appointments.values(), key=lambda item: item.start_at)

    async def get_by_slot(self, *, start_at_iso: str) -> Appointment | None:
        async with self._lock:
            return next(
                (
                    appointment
                    for appointment in self._appointments.values()
                    if appointment.start_at.isoformat() == start_at_iso
                ),
                None,
            )

    async def get(self, appointment_id: UUID) -> Appointment | None:
        async with self._lock:
            return self._appointments.get(appointment_id)

