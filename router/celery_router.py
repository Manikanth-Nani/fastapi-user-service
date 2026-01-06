from celery.result import AsyncResult
from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

router = APIRouter()


@router.get("/task/{task_id}",
            summary="Gets the details of background celery task",
            description="This endpoint Gets the details of background task."
            )
async def background_task_details(task_id: str):
    """
    Gets the details of background task.

    Args:
        task_id (str): background task id.

    Returns:
        dict: background task details
    """
    task = AsyncResult(task_id)
    response = {
        "task id": task_id,
        "task status": task.status,
        "task result": task.result
    }
    return JSONResponse(
        content=response,
        status_code=status.HTTP_200_OK
    )
