import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.api.dependencies import get_container, get_voice_session_service
from app.core.errors import AppError
from app.domain.realtime import RealtimeSessionRequest, RealtimeSessionResponse
from app.main import create_app
from app.services.voice_session_service import VoiceSessionService


class FakeVoiceProvider:
    async def create_session(
        self,
        request: RealtimeSessionRequest,
    ) -> RealtimeSessionResponse:
        assert request.sdp == "v=0\r\n"
        return RealtimeSessionResponse(
            call_id="call_test_123",
            sdp="v=0\r\na=answer\r\n",
            provider="openai_realtime",
        )


class FailingVoiceProvider:
    async def create_session(
        self,
        request: RealtimeSessionRequest,
    ) -> RealtimeSessionResponse:
        raise AppError(
            code="realtime_provider_unavailable",
            message="Realtime provider is temporarily unavailable.",
            status_code=502,
        )


def app_with_voice_service(service: VoiceSessionService) -> FastAPI:
    get_container.cache_clear()
    app = create_app()
    app.dependency_overrides[get_voice_session_service] = lambda: service
    return app


async def test_realtime_session_uses_mocked_provider_without_exposing_api_key() -> None:
    app = app_with_voice_service(VoiceSessionService(FakeVoiceProvider()))
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/realtime/session", json={"sdp": "v=0\r\n"})

    assert response.status_code == 200
    body = response.json()
    assert body == {
        "call_id": "call_test_123",
        "sdp": "v=0\r\na=answer\r\n",
        "provider": "openai_realtime",
    }
    assert "api_key" not in str(body).lower()
    assert "sk-" not in str(body)


async def test_realtime_session_maps_provider_failure_to_safe_error() -> None:
    app = app_with_voice_service(VoiceSessionService(FailingVoiceProvider()))
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/realtime/session", json={"sdp": "v=0\r\n"})

    assert response.status_code == 502
    assert response.json() == {
        "ok": False,
        "error": "realtime_provider_unavailable",
        "message": "Realtime provider is temporarily unavailable.",
    }


async def test_realtime_session_validates_sdp_input() -> None:
    app = app_with_voice_service(VoiceSessionService(FakeVoiceProvider()))
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/realtime/session", json={"sdp": ""})

    assert response.status_code == 422


@pytest.mark.parametrize("payload", [{"sdp": "v=0\r\n", "extra": "nope"}, {}])
async def test_realtime_session_rejects_invalid_payload(payload: dict[str, str]) -> None:
    app = app_with_voice_service(VoiceSessionService(FakeVoiceProvider()))
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/realtime/session", json=payload)

    assert response.status_code == 422