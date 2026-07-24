from functools import lru_cache

from app.core.config import get_settings
from app.providers.openai_realtime import OpenAIRealtimeProvider
from app.services.appointment_service import AppointmentService
from app.services.availability_service import AvailabilityService
from app.services.business_service import BusinessInformationService
from app.services.conversation_service import ConversationService
from app.services.escalation_service import EscalationService
from app.services.voice_session_service import VoiceSessionService
from app.stores.memory import InMemoryAppointmentStore
from app.stores.protocols import AppointmentStore
from app.tools.executor import ToolExecutor
from app.tools.handlers import ToolHandlers
from app.tools.registry import ToolRegistry


class ServiceContainer:
    def __init__(self) -> None:
        self.appointment_store: AppointmentStore = InMemoryAppointmentStore()
        self.business_service = BusinessInformationService()
        self.availability_service = AvailabilityService(self.appointment_store)
        self.appointment_service = AppointmentService(
            appointment_store=self.appointment_store,
            availability_service=self.availability_service,
        )
        self.escalation_service = EscalationService()
        self.voice_session_service = VoiceSessionService(OpenAIRealtimeProvider(get_settings()))
        handlers = ToolHandlers(
            appointment_service=self.appointment_service,
            availability_service=self.availability_service,
            business_service=self.business_service,
            escalation_service=self.escalation_service,
        )
        self.tool_registry = ToolRegistry.from_handlers(handlers)
        self.tool_executor = ToolExecutor(self.tool_registry)
        self.conversation_service = ConversationService(self.tool_executor)


@lru_cache
def get_container() -> ServiceContainer:
    return ServiceContainer()


def get_business_service() -> BusinessInformationService:
    return get_container().business_service


def get_appointment_service() -> AppointmentService:
    return get_container().appointment_service


def get_tool_executor() -> ToolExecutor:
    return get_container().tool_executor


def get_voice_session_service() -> VoiceSessionService:
    return get_container().voice_session_service


def get_conversation_service() -> ConversationService:
    return get_container().conversation_service