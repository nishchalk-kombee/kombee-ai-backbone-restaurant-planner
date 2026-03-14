from fastapi import APIRouter, Depends

from backbone.dependencies import get_orchestrator
from backbone.orchestrator import AIOrchestrator
from backbone.schemas import OrchestrationRequest, OrchestrationResponse


router = APIRouter(prefix="/api/v1", tags=["orchestration"])


@router.post("/orchestrate", response_model=OrchestrationResponse)
async def orchestrate(
    request: OrchestrationRequest,
    orchestrator: AIOrchestrator = Depends(get_orchestrator),
) -> OrchestrationResponse:
    return await orchestrator.handle(request)
