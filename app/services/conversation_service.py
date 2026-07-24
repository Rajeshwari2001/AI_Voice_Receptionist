from __future__ import annotations

import re
from datetime import datetime
from typing import Literal

from app.core.errors import AppError
from app.domain.conversation import ConversationRequest, ConversationResponse, ConversationToolEvent
from app.domain.tools import ToolExecuteRequest
from app.tools.executor import ToolExecutor

ConversationIntent = Literal[
    "business_question",
    "availability",
    "booking_details_needed",
    "booking_confirmation_requested",
    "appointment_created",
    "escalation",
    "tool_failure",
]


class ConversationService:
    def __init__(self, tool_executor: ToolExecutor) -> None:
        self._tool_executor = tool_executor

    async def respond(self, request: ConversationRequest) -> ConversationResponse:
        message = request.message.strip()
        lower_message = message.lower()

        if self._needs_escalation(lower_message):
            return await self._execute_tool_response(
                intent="escalation",
                tool_name="transfer_to_human",
                arguments={"reason": message},
                success_reply="I will hand this to a human receptionist for safe follow-up.",
                failure_reply=(
                    "I could not complete the handoff, "
                    "but a human receptionist should follow up."
                ),
            )

        pending = dict(request.pending_booking or {})
        collected = self._collect_booking_details(message, pending)
        if pending or self._looks_like_booking(lower_message):
            return await self._handle_booking(message, lower_message, collected)

        if self._looks_like_availability(lower_message):
            date_value = self._extract_date(message)
            if date_value is None:
                return ConversationResponse(
                    reply="What date should I check for availability?",
                    intent="booking_details_needed",
                    pending_booking={"requested_action": "check_availability"},
                )
            return await self._availability_response(date_value, self._extract_service(message))

        return await self._business_response(lower_message)

    async def _business_response(self, lower_message: str) -> ConversationResponse:
        topic = self._business_topic(lower_message)
        try:
            result = await self._tool_executor.execute(
                ToolExecuteRequest(name="get_business_information", arguments={"topic": topic})
            )
        except AppError as exc:
            return self._tool_failure("get_business_information", exc)

        information = result.result["information"]
        reply = (
            f"{information['name']} is at {information['address']}. "
            f"Services include {', '.join(information['services'])}. "
            f"Appointments are {information['appointment_duration_minutes']} minutes."
        )
        if topic == "hours":
            reply = "; ".join(
                f"{item['day']} {item['opens']}-{item['closes']}"
                for item in information["hours"]
            )
        elif topic == "contact":
            reply = (
                f"You can reach {information['name']} at "
                f"{information['phone']} or {information['email']}."
            )

        return ConversationResponse(
            reply=reply,
            intent="business_question",
            tool_events=[
                ConversationToolEvent(
                    name="get_business_information",
                    ok=True,
                    result=result.result,
                )
            ],
        )

    async def _availability_response(
        self,
        date_value: str,
        service: str | None,
    ) -> ConversationResponse:
        arguments: dict[str, str] = {"date": date_value}
        if service is not None:
            arguments["service"] = service
        try:
            result = await self._tool_executor.execute(
                ToolExecuteRequest(name="check_availability", arguments=arguments)
            )
        except AppError as exc:
            return self._tool_failure("check_availability", exc)

        slots = result.result["slots"]
        if not slots:
            reply = "I do not see any available slots for that date."
        else:
            times = [slot["start_at"][11:16] for slot in slots[:3]]
            reply = f"I found availability at {', '.join(times)}."
        return ConversationResponse(
            reply=reply,
            intent="availability",
            tool_events=[
                ConversationToolEvent(name="check_availability", ok=True, result=result.result)
            ],
        )

    async def _handle_booking(
        self,
        message: str,
        lower_message: str,
        details: dict[str, str],
    ) -> ConversationResponse:
        required_fields = ["customer_name", "contact_detail", "start_at", "service"]
        missing = [field for field in required_fields if field not in details]
        if missing:
            return ConversationResponse(
                reply=f"I can help book that. Please provide: {', '.join(missing)}.",
                intent="booking_details_needed",
                pending_booking=details,
            )

        if not self._is_confirmed(lower_message):
            summary = (
                f"Please confirm this booking: {details['customer_name']} for "
                f"{details['service']} on {details['start_at']} with contact "
                f"{details['contact_detail']}."
            )
            return ConversationResponse(
                reply=f"{summary} Reply with confirm to create it.",
                intent="booking_confirmation_requested",
                pending_booking=details,
            )

        arguments = {**details, "confirmation": "confirmed"}
        try:
            result = await self._tool_executor.execute(
                ToolExecuteRequest(name="create_appointment", arguments=arguments)
            )
        except AppError as exc:
            return self._tool_failure("create_appointment", exc, pending_booking=details)

        return ConversationResponse(
            reply=f"Your appointment is confirmed. Reference {result.result['id']}.",
            intent="appointment_created",
            tool_events=[
                ConversationToolEvent(name="create_appointment", ok=True, result=result.result)
            ],
        )

    async def _execute_tool_response(
        self,
        *,
        intent: ConversationIntent,
        tool_name: str,
        arguments: dict[str, str],
        success_reply: str,
        failure_reply: str,
    ) -> ConversationResponse:
        try:
            request = ToolExecuteRequest(name=tool_name, arguments=arguments)
            result = await self._tool_executor.execute(request)
        except AppError as exc:
            return ConversationResponse(
                reply=failure_reply,
                intent="tool_failure",
                tool_events=[ConversationToolEvent(name=tool_name, ok=False, error=exc.code)],
            )
        return ConversationResponse(
            reply=success_reply,
            intent=intent,
            tool_events=[ConversationToolEvent(name=tool_name, ok=True, result=result.result)],
        )

    def _tool_failure(
        self,
        tool_name: str,
        exc: AppError,
        pending_booking: dict[str, str] | None = None,
    ) -> ConversationResponse:
        return ConversationResponse(
            reply=(
                "I could not complete that safely. "
                "Please try again or ask for a human receptionist."
            ),
            intent="tool_failure",
            pending_booking=pending_booking,
            tool_events=[ConversationToolEvent(name=tool_name, ok=False, error=exc.code)],
        )

    def _collect_booking_details(self, message: str, existing: dict[str, str]) -> dict[str, str]:
        details = {key: value for key, value in existing.items() if value}
        name_match = re.search(
            r"(?:name is|for)\s+([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*)",
            message,
        )
        email_match = re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", message)
        date_match = self._extract_date(message)
        time_match = re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", message)
        service = self._extract_service(message)

        if name_match:
            details["customer_name"] = name_match.group(1)
        if email_match:
            details["contact_detail"] = email_match.group(0)
        if date_match and time_match:
            hour = time_match.group(1).zfill(2)
            minute = time_match.group(2)
            details["start_at"] = f"{date_match}T{hour}:{minute}:00"
        if service:
            details["service"] = service
        return details

    def _extract_date(self, message: str) -> str | None:
        date_match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", message)
        if date_match is None:
            return None
        try:
            datetime.strptime(date_match.group(1), "%Y-%m-%d")
        except ValueError:
            return None
        return date_match.group(1)

    def _extract_service(self, message: str) -> str | None:
        lower_message = message.lower()
        for service in ["cleaning", "exam", "whitening", "emergency consultation"]:
            if service in lower_message:
                return service
        return None

    def _business_topic(self, lower_message: str) -> str | None:
        if "hour" in lower_message or "open" in lower_message:
            return "hours"
        if "phone" in lower_message or "email" in lower_message or "contact" in lower_message:
            return "contact"
        return None

    def _needs_escalation(self, lower_message: str) -> bool:
        terms = ["human", "person", "emergency", "unsupported"]
        return any(term in lower_message for term in terms)

    def _looks_like_availability(self, lower_message: str) -> bool:
        return any(term in lower_message for term in ["available", "availability", "slot"])

    def _looks_like_booking(self, lower_message: str) -> bool:
        return any(term in lower_message for term in ["book", "appointment", "schedule", "confirm"])

    def _is_confirmed(self, lower_message: str) -> bool:
        return "confirm" in lower_message or "yes" in lower_message