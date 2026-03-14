from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from restaurant.dependencies import get_restaurant_planner
from restaurant.schemas import DatabaseStatus, RestaurantPlanRequest, RestaurantPlanResponse, RestaurantUser
from restaurant.service import RestaurantInventoryPlanner


router = APIRouter(prefix="/api/v1/restaurant", tags=["restaurant"])


@router.get("/status", response_model=DatabaseStatus)
def get_status(planner: RestaurantInventoryPlanner = Depends(get_restaurant_planner)) -> DatabaseStatus:
    return planner.get_status()


@router.get("/users", response_model=list[RestaurantUser])
def list_users(planner: RestaurantInventoryPlanner = Depends(get_restaurant_planner)) -> list[RestaurantUser]:
    return planner.list_users()


@router.post("/plan", response_model=RestaurantPlanResponse)
async def plan_from_text(
    request: RestaurantPlanRequest,
    planner: RestaurantInventoryPlanner = Depends(get_restaurant_planner),
) -> RestaurantPlanResponse:
    try:
        return await planner.plan(
            user_id=request.user_id,
            planning_days=request.planning_days,
            include_summary=request.include_summary,
            menu_text=request.menu_text,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/plan/upload", response_model=RestaurantPlanResponse)
async def plan_from_upload(
    user_id: int = Form(1),
    planning_days: int = Form(7),
    include_summary: bool = Form(True),
    menu_text: str = Form(""),
    menu_file: UploadFile | None = File(None),
    planner: RestaurantInventoryPlanner = Depends(get_restaurant_planner),
) -> RestaurantPlanResponse:
    try:
        file_bytes = await menu_file.read() if menu_file else None
        filename = menu_file.filename if menu_file else None
        return await planner.plan(
            user_id=user_id,
            planning_days=planning_days,
            include_summary=include_summary,
            menu_text=menu_text,
            file_bytes=file_bytes,
            filename=filename,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
