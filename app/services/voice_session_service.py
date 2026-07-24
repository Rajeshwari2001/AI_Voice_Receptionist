from app.domain.realtime import RealtimeSessionRequest, RealtimeSessionResponse
from app.providers.voice import VoiceSessionProvider


class VoiceSessionService:
    def __init__(self, provider: VoiceSessionProvider) -> None:
        self._provider = provider

    async def create_session(
        self,
        request: RealtimeSessionRequest,
    ) -> RealtimeSessionResponse:
        return await self._provider.create_session(request)