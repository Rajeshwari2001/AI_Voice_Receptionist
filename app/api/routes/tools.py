from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_tool_executor
from app.domain.tools import ToolExecuteRequest, ToolExecuteResponse
from app.tools.executor import ToolExecutor

router = APIRouter(prefix="/api/tools", tags=["tools"])

ToolExecutorDependency = Annotated[ToolExecutor, Depends(get_tool_executor)]


@router.post("/execute", response_model=ToolExecuteResponse)
async def execute_tool(
    request: ToolExecuteRequest,
    executor: ToolExecutorDependency,
) -> ToolExecuteResponse:
    return await executor.execute(request)