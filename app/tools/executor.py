from typing import Any

from pydantic import ValidationError

from app.core.errors import ValidationAppError
from app.domain.tools import ToolExecuteRequest, ToolExecuteResponse
from app.tools.registry import ToolRegistry


class ToolExecutor:
    def __init__(self, registry: ToolRegistry) -> None:
        self._registry = registry

    async def execute(self, request: ToolExecuteRequest) -> ToolExecuteResponse:
        tool = self._registry.get(request.name)
        try:
            arguments = tool.definition.input_model.model_validate(request.arguments)
        except ValidationError as exc:
            raise ValidationAppError("Tool arguments did not match the approved schema.") from exc

        result = await tool.handler(arguments)
        return ToolExecuteResponse(ok=True, result=self._dump_result(result))

    def _dump_result(self, result: Any) -> dict[str, Any]:
        if hasattr(result, "model_dump"):
            dumped = result.model_dump(mode="json")
            if isinstance(dumped, dict):
                return dumped
        raise TypeError("Tool handlers must return Pydantic models.")

