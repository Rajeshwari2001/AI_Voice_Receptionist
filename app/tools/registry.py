from collections.abc import Awaitable, Callable
from typing import Any

from pydantic import BaseModel

from app.core.errors import NotFoundError
from app.domain.appointments import AppointmentCreateRequest
from app.domain.availability import AvailabilityRequest
from app.domain.escalation import EscalationRequest
from app.tools.handlers import GetBusinessInformationInput, ToolHandlers

ToolCallback = Callable[[Any], Awaitable[BaseModel]]


class ToolDefinition(BaseModel):
    name: str
    input_model: type[BaseModel]
    output_model: type[BaseModel]


class RegisteredTool:
    def __init__(
        self,
        *,
        definition: ToolDefinition,
        handler: ToolCallback,
    ) -> None:
        self.definition = definition
        self.handler = handler


class ToolRegistry:
    def __init__(self, tools: dict[str, RegisteredTool]) -> None:
        self._tools = tools

    @classmethod
    def from_handlers(cls, handlers: ToolHandlers) -> "ToolRegistry":
        tools = {
            "get_business_information": RegisteredTool(
                definition=ToolDefinition(
                    name="get_business_information",
                    input_model=GetBusinessInformationInput,
                    output_model=BaseModel,
                ),
                handler=handlers.get_business_information,
            ),
            "check_availability": RegisteredTool(
                definition=ToolDefinition(
                    name="check_availability",
                    input_model=AvailabilityRequest,
                    output_model=BaseModel,
                ),
                handler=handlers.check_availability,
            ),
            "create_appointment": RegisteredTool(
                definition=ToolDefinition(
                    name="create_appointment",
                    input_model=AppointmentCreateRequest,
                    output_model=BaseModel,
                ),
                handler=handlers.create_appointment,
            ),
            "transfer_to_human": RegisteredTool(
                definition=ToolDefinition(
                    name="transfer_to_human",
                    input_model=EscalationRequest,
                    output_model=BaseModel,
                ),
                handler=handlers.transfer_to_human,
            ),
        }
        return cls(tools)

    def get(self, name: str) -> RegisteredTool:
        tool = self._tools.get(name)
        if tool is None:
            raise NotFoundError(f"Unknown tool: {name}")
        return tool

    def list_names(self) -> list[str]:
        return sorted(self._tools)