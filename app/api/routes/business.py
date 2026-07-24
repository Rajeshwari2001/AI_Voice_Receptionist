from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.dependencies import get_business_service
from app.domain.business import BusinessInformationResponse
from app.services.business_service import BusinessInformationService

router = APIRouter(prefix="/api/business", tags=["business"])

BusinessServiceDependency = Annotated[BusinessInformationService, Depends(get_business_service)]


@router.get("", response_model=BusinessInformationResponse)
async def get_business_information(
    service: BusinessServiceDependency,
    topic: str | None = None,
) -> BusinessInformationResponse:
    return await service.get_information(topic)