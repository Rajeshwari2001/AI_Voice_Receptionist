from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_voice_session_service
from app.domain.realtime import RealtimeSessionRequest, RealtimeSessionResponse
from app.services.voice_session_service import VoiceSessionService

router = APIRouter(prefix="/api/realtime", tags=["realtime"])

VoiceSessionServiceDependency = Annotated[
    VoiceSessionService,
    Depends(get_voice_session_service),
]


@router.post("/session", response_model=RealtimeSessionResponse)
async def create_realtime_session(
    request: RealtimeSessionRequest,
    service: VoiceSessionServiceDependency,
) -> RealtimeSessionResponse:
    return await service.create_session(request)