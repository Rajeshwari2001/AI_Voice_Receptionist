from httpx import ASGITransport, AsyncClient

from app.api.dependencies import get_container
from app.main import create_app


async def test_conversation_api_booking_flow() -> None:
    get_container.cache_clear()
    app = create_app()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        collect = await client.post(
            "/api/conversation/respond",
            json={
                "message": (
                    "Please book cleaning for Avery Patient on 2027-01-04 at 09:00 "
                    "avery@example.com"
                )
            },
        )
        confirm = await client.post(
            "/api/conversation/respond",
            json={"message": "confirm", "pending_booking": collect.json()["pending_booking"]},
        )
        appointments = await client.get("/api/appointments")

    assert collect.status_code == 200
    assert collect.json()["intent"] == "booking_confirmation_requested"
    assert confirm.status_code == 200
    assert confirm.json()["intent"] == "appointment_created"
    assert len(appointments.json()) == 1


async def test_conversation_api_recovers_from_unavailable_slot() -> None:
    get_container.cache_clear()
    app = create_app()
    transport = ASGITransport(app=app)
    pending = {
        "customer_name": "Avery Patient",
        "contact_detail": "avery@example.com",
        "start_at": "2027-01-02T09:00:00",
        "service": "cleaning",
    }

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/conversation/respond",
            json={"message": "confirm", "pending_booking": pending},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["intent"] == "tool_failure"
    assert body["tool_events"][0]["error"] == "validation_error"
    assert "could not complete" in body["reply"]


async def test_conversation_api_rejects_invalid_payload() -> None:
    app = create_app()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/conversation/respond", json={"message": ""})

    assert response.status_code == 422