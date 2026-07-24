from app.domain.escalation import EscalationRequest, EscalationResult


class EscalationService:
    async def transfer_to_human(self, request: EscalationRequest) -> EscalationResult:
        reason = request.reason.strip()
        return EscalationResult(
            message=f"A human receptionist handoff has been simulated for: {reason}",
            callback_guidance="Please leave a callback number with the clinic receptionist.",
        )

