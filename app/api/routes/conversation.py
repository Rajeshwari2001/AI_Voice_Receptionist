from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_conversation_service
from app.domain.conversation import ConversationRequest, ConversationResponse
from app.services.conversation_service import ConversationService

router = APIRouter(prefix="/api/conversation", tags=["conversation"])

ConversationServiceDependency = Annotated[
    ConversationService,
    Depends(get_conversation_service),
]


@router.post("/respond", response_model=ConversationResponse)
async def respond_to_conversation(
    request: ConversationRequest,
    service: ConversationServiceDependency,
) -> ConversationResponse:
    return await service.respond(request)