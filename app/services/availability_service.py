from datetime import date, datetime, time, timedelta

from app.domain.availability import AvailabilityRequest, AvailabilityResponse, AvailabilitySlot
from app.stores.protocols import AppointmentStore


class AvailabilityService:
    def __init__(self, appointment_store: AppointmentStore) -> None:
        self._appointment_store = appointment_store
        self._default_service = "general appointment"

    async def check_availability(self, request: AvailabilityRequest) -> AvailabilityResponse:
        slots = self._candidate_slots(request.date, request.service or self._default_service)

        if request.preferred_start_time is not None:
            slots = [slot for slot in slots if slot.start_at.time() >= request.preferred_start_time]
        if request.preferred_end_time is not None:
            slots = [slot for slot in slots if slot.end_at.time() <= request.preferred_end_time]

        available_slots: list[AvailabilitySlot] = []
        for slot in slots:
            existing = await self._appointment_store.get_by_slot(
                start_at_iso=slot.start_at.isoformat()
            )
            if existing is None:
                available_slots.append(slot)

        return AvailabilityResponse(slots=available_slots)

    async def is_available(self, start_at: datetime, service: str) -> bool:
        request = AvailabilityRequest(date=start_at.date(), service=service)
        response = await self.check_availability(request)
        return any(slot.start_at == start_at for slot in response.slots)

    def _candidate_slots(self, target_date: date, service: str) -> list[AvailabilitySlot]:
        if target_date.weekday() >= 5:
            return []

        close_time = time(hour=15) if target_date.weekday() == 4 else time(hour=17)
        current = datetime.combine(target_date, time(hour=9))
        close_at = datetime.combine(target_date, close_time)
        slots: list[AvailabilitySlot] = []

        while current + timedelta(minutes=30) <= close_at:
            end_at = current + timedelta(minutes=30)
            slots.append(AvailabilitySlot(start_at=current, end_at=end_at, service=service))
            current = end_at

        return slots