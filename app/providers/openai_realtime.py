import json
from http import HTTPStatus
from typing import Any

import httpx

from app.core.config import Settings
from app.core.errors import AppError
from app.domain.realtime import (
    RealtimeSessionConfig,
    RealtimeSessionRequest,
    RealtimeSessionResponse,
)
from app.providers.voice import VoiceSessionProvider

REALTIME_RECEPTIONIST_INSTRUCTIONS = """
You are a warm, concise receptionist for Bright Smile Dental. Use the available tools for
business information, availability, appointment booking, and human escalation. Never invent
availability or appointment confirmations. Before calling create_appointment, confirm the
patient name, contact email, service, date, and time, and set confirmation to "confirmed"
only after the patient explicitly confirms. If a scheduling tool fails, do not say you are
connecting a human receptionist unless the caller asks for one or the request is urgent. Instead,
apologize, say the scheduling system could not complete the request, and offer to collect details
for follow-up.
""".strip()


def realtime_tool_definitions() -> list[dict[str, Any]]:
    return [
        {
            "type": "function",
            "name": "get_business_information",
            "description": (
                "Get Bright Smile Dental hours, contact details, services, policies, "
                "or general business information."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "enum": ["hours", "contact", "services", "policies", "general"],
                        "description": "The business information topic the caller asked about.",
                    }
                },
                "additionalProperties": False,
            },
        },
        {
            "type": "function",
            "name": "check_availability",
            "description": (
                "Check appointment availability for a date and optional preferred "
                "time or service."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "date": {"type": "string", "format": "date"},
                    "preferred_start_time": {
                        "type": "string",
                        "description": "Optional earliest preferred time in HH:MM:SS format.",
                    },
                    "preferred_end_time": {
                        "type": "string",
                        "description": "Optional latest preferred time in HH:MM:SS format.",
                    },
                    "service": {"type": "string", "maxLength": 120},
                },
                "required": ["date"],
                "additionalProperties": False,
            },
        },
        {
            "type": "function",
            "name": "create_appointment",
            "description": (
                "Create an appointment after the caller explicitly confirms "
                "all booking details."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_name": {"type": "string", "minLength": 1, "maxLength": 120},
                    "contact_detail": {"type": "string", "format": "email"},
                    "start_at": {
                        "type": "string",
                        "format": "date-time",
                        "description": "Appointment start time as an ISO 8601 local datetime.",
                    },
                    "service": {"type": "string", "minLength": 1, "maxLength": 120},
                    "confirmation": {"type": "string", "const": "confirmed"},
                },
                "required": [
                    "customer_name",
                    "contact_detail",
                    "start_at",
                    "service",
                    "confirmation",
                ],
                "additionalProperties": False,
            },
        },
        {
            "type": "function",
            "name": "transfer_to_human",
            "description": (
                "Escalate to a human receptionist for emergencies, unsupported "
                "requests, or caller preference."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "reason": {"type": "string", "minLength": 1, "maxLength": 500}
                },
                "required": ["reason"],
                "additionalProperties": False,
            },
        },
    ]


class OpenAIRealtimeProvider(VoiceSessionProvider):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def create_session(
        self,
        request: RealtimeSessionRequest,
    ) -> RealtimeSessionResponse:
        api_key = self._settings.openai_api_key
        if api_key is None:
            raise AppError(
                code="realtime_not_configured",
                message="Realtime voice is not configured.",
                status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            )

        session = RealtimeSessionConfig(
            model=request.model or self._settings.openai_realtime_model,
            instructions=request.instructions or REALTIME_RECEPTIONIST_INSTRUCTIONS,
            tools=realtime_tool_definitions(),
            audio={
                "input": {"format": {"type": "audio/pcm", "rate": 24000}},
                "output": {
                    "format": {"type": "audio/pcm", "rate": 24000},
                    "voice": request.voice or self._settings.openai_realtime_voice,
                },
            },
        )

        try:
            async with httpx.AsyncClient(
                timeout=self._settings.openai_request_timeout_seconds
            ) as client:
                response = await client.post(
                    f"{self._settings.openai_base_url}/v1/realtime/calls",
                    headers={"Authorization": f"Bearer {api_key.get_secret_value()}"},
                    files={
                        "sdp": (None, request.sdp, "application/sdp"),
                        "session": (
                            None,
                            json.dumps(session.model_dump(exclude_none=True)),
                            "application/json",
                        ),
                    },
                )
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise AppError(
                code="realtime_provider_error",
                message="Realtime provider rejected the session request.",
                status_code=HTTPStatus.BAD_GATEWAY,
            ) from exc
        except httpx.HTTPError as exc:
            raise AppError(
                code="realtime_provider_unavailable",
                message="Realtime provider is temporarily unavailable.",
                status_code=HTTPStatus.BAD_GATEWAY,
            ) from exc

        return RealtimeSessionResponse(
            call_id=response.headers.get("Location"),
            sdp=response.text,
            provider="openai_realtime",
        )