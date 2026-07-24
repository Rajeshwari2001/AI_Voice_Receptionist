from httpx import ASGITransport, AsyncClient

from app.api.dependencies import get_container
from app.main import create_app


async def test_get_business_api_returns_information() -> None:
    get_container.cache_clear()
    app = create_app()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/business")

    assert response.status_code == 200
    assert response.json()["information"]["name"] == "Bright Smile Dental"


async def test_tools_api_checks_availability() -> None:
    get_container.cache_clear()
    app = create_app()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/tools/execute",
            json={"name": "check_availability", "arguments": {"date": "2027-01-04"}},
        )

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["result"]["slots"]


async def test_tools_api_rejects_unconfirmed_booking() -> None:
    get_container.cache_clear()
    app = create_app()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/tools/execute",
            json={
                "name": "create_appointment",
                "arguments": {
                    "customer_name": "Avery Patient",
                    "contact_detail": "avery@example.com",
                    "start_at": "2027-01-04T09:00:00",
                    "service": "cleaning",
                    "confirmation": "yes",
                },
            },
        )

    assert response.status_code == 400
    assert response.json() == {
        "ok": False,
        "error": "validation_error",
        "message": "Tool arguments did not match the approved schema.",
    }


async def test_tools_api_creates_and_lists_appointment() -> None:
    get_container.cache_clear()
    app = create_app()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        create_response = await client.post(
            "/api/tools/execute",
            json={
                "name": "create_appointment",
                "arguments": {
                    "customer_name": "Avery Patient",
                    "contact_detail": "avery@example.com",
                    "start_at": "2027-01-04T09:00:00",
                    "service": "cleaning",
                    "confirmation": "confirmed",
                },
            },
        )
        list_response = await client.get("/api/appointments")

    assert create_response.status_code == 200
    assert create_response.json()["result"]["customer_name"] == "Avery Patient"
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


async def test_tools_api_rejects_unknown_tool() -> None:
    get_container.cache_clear()
    app = create_app()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/tools/execute",
            json={"name": "unsafe_tool", "arguments": {}},
        )

    assert response.status_code == 404
    assert response.json()["error"] == "not_found"

async def test_tools_api_creates_appointment_with_timezone_datetime() -> None:
    get_container.cache_clear()
    app = create_app()
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        create_response = await client.post(
            "/api/tools/execute",
            json={
                "name": "create_appointment",
                "arguments": {
                    "customer_name": "Casey Patient",
                    "contact_detail": "casey@example.com",
                    "start_at": "2027-01-04T09:00:00Z",
                    "service": "cleaning",
                    "confirmation": "confirmed",
                },
            },
        )
        list_response = await client.get("/api/appointments")

    assert create_response.status_code == 200
    assert create_response.json()["result"]["start_at"] == "2027-01-04T09:00:00"
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1
