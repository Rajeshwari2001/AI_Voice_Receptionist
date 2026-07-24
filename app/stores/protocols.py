from typing import Protocol
from uuid import UUID

from app.domain.appointments import Appointment


class AppointmentStore(Protocol):
    async def create(self, appointment: Appointment) -> Appointment: ...

    async def list(self) -> list[Appointment]: ...

    async def get_by_slot(self, *, start_at_iso: str) -> Appointment | None: ...

    async def get(self, appointment_id: UUID) -> Appointment | None: ...

