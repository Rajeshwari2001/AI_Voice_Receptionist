from app.api.dependencies import get_container
from app.domain.conversation import ConversationRequest
from app.services.conversation_service import ConversationService


def conversation_service() -> ConversationService:
    get_container.cache_clear()
    return get_container().conversation_service


async def test_conversation_answers_business_question() -> None:
    service = conversation_service()

    response = await service.respond(ConversationRequest(message="What are your hours?"))

    assert response.intent == "business_question"
    assert "Monday" in response.reply
    assert response.tool_events[0].name == "get_business_information"


async def test_conversation_checks_availability() -> None:
    service = conversation_service()

    response = await service.respond(
        ConversationRequest(message="Do you have availability for cleaning on 2027-01-04?")
    )

    assert response.intent == "availability"
    assert "09:00" in response.reply
    assert response.tool_events[0].name == "check_availability"


async def test_conversation_collects_missing_booking_details() -> None:
    service = conversation_service()

    response = await service.respond(ConversationRequest(message="I want to book an appointment"))

    assert response.intent == "booking_details_needed"
    assert response.pending_booking == {}
    assert "customer_name" in response.reply


async def test_conversation_requests_confirmation_before_booking() -> None:
    service = conversation_service()

    response = await service.respond(
        ConversationRequest(
            message=(
                "Please book cleaning for Avery Patient on 2027-01-04 at 09:00 "
                "avery@example.com"
            )
        )
    )

    assert response.intent == "booking_confirmation_requested"
    assert response.pending_booking is not None
    assert "Reply with confirm" in response.reply


async def test_conversation_creates_confirmed_appointment_once() -> None:
    service = conversation_service()
    pending = {
        "customer_name": "Avery Patient",
        "contact_detail": "avery@example.com",
        "start_at": "2027-01-04T09:00:00",
        "service": "cleaning",
    }

    created = await service.respond(ConversationRequest(message="confirm", pending_booking=pending))
    duplicate = await service.respond(
        ConversationRequest(message="confirm", pending_booking=pending)
    )

    assert created.intent == "appointment_created"
    assert duplicate.intent == "tool_failure"
    assert duplicate.tool_events[0].error == "conflict"


async def test_conversation_escalates_to_human() -> None:
    service = conversation_service()

    response = await service.respond(ConversationRequest(message="I need a human please"))

    assert response.intent == "escalation"
    assert response.tool_events[0].name == "transfer_to_human"