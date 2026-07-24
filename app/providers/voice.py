from typing import Protocol

from app.domain.realtime import RealtimeSessionRequest, RealtimeSessionResponse


class VoiceSessionProvider(Protocol):
    async def create_session(
        self,
        request: RealtimeSessionRequest,
    ) -> RealtimeSessionResponse: ...