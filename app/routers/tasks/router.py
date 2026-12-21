"""API routes for task management and execution operations."""

from fastapi import APIRouter, BackgroundTasks, Depends

from app.connections.connection import master_connection
from app.routers.auth.methods import _get_user_from_token, check_module_access

from . import methods as run_methods
from . import schemas as run_schemas

router = APIRouter()
this_api = "/api/tasks"


@router.post("/list", response_model=run_schemas.ListTasksResponse)
def list_model_tasks(
    request: run_schemas.ListTasksRequest,
    user_data: tuple = Depends(_get_user_from_token),
) -> run_schemas.ListTasksResponse:
    useremail, _display_name, _role_name = user_data
    model_name = request.model_name
    project_name = request.project_name
    with master_connection() as cursor:
        tasks = run_methods.list_model_tasks(cursor, useremail, model_name, project_name)
    return run_schemas.ListTasksResponse(tasks=tasks)


@router.post("/run", response_model=run_schemas.runningTaskInfo)
def run_model_task(
    request: run_schemas.runTaskRequest,
    user_data: tuple = Depends(_get_user_from_token),
) -> run_schemas.runningTaskInfo:
    useremail, _display_name, role_name = user_data
    model_name = request.model_name
    project_name = request.project_name
    task_code = request.task_code
    task_param_values = request.task_params
    with master_connection() as cursor:
        check_module_access(cursor, role_name, this_api)
        task_id, task_name, model_name, project_name, task_type = run_methods.run_model_task(
            cursor, useremail, model_name, project_name, task_code, task_param_values
        )
    return run_schemas.runningTaskInfo(
        task_id=task_id, task_type=task_type, task_name=task_name, model_name=model_name, project_name=project_name
    )


@router.post("/running", response_model=run_schemas.runningTasksResponse)
def get_running_tasks(
    background_tasks: BackgroundTasks,
    user_data: tuple = Depends(_get_user_from_token),
) -> run_schemas.runningTasksResponse:
    useremail, _display_name, _role_name = user_data
    with master_connection() as cursor:
        running_tasks = run_methods.get_running_tasks(cursor, useremail, background_tasks)
    return run_schemas.runningTasksResponse(running_tasks=running_tasks)


@router.post("/status", response_model=run_schemas.TaskStatusResponse)
def get_task_status(
    request: run_schemas.taskStatusRequest,
    user_data: tuple = Depends(_get_user_from_token),
) -> run_schemas.TaskStatusResponse:
    useremail, _display_name, _role_name = user_data
    task_id = request.task_id
    with master_connection() as cursor:
        status, task_type = run_methods.get_task_status(cursor, task_id, useremail)
    return run_schemas.TaskStatusResponse(message=status, task_type=task_type)


@router.post("/details", response_model=run_schemas.taskDetailsResponse)
def get_task_details(
    request: run_schemas.taskDetailsRequest,
    user_data: tuple = Depends(_get_user_from_token),
) -> run_schemas.taskDetailsResponse:
    useremail, _display_name, _role_name = user_data
    task_id = request.task_id
    model_name = request.model_name
    project_name = request.project_name
    with master_connection() as cursor:
        task_details = run_methods.get_task_details(cursor, task_id, useremail, model_name, project_name)
    return run_schemas.taskDetailsResponse(**task_details)


@router.post("/cancel", response_model=run_schemas.MessageResponse)
def cancel_task(
    request: run_schemas.taskStatusRequest,
    user_data: tuple = Depends(_get_user_from_token),
) -> run_schemas.MessageResponse:
    useremail, _display_name, _role_name = user_data
    task_id = request.task_id
    with master_connection() as cursor:
        status = run_methods.cancel_task(cursor, task_id, useremail)
    return run_schemas.MessageResponse(message=status)


@router.post("/restore-db", response_model=run_schemas.MessageResponse)
def restore_db(
    request: run_schemas.taskDetailsRequest,
    user_data: tuple = Depends(_get_user_from_token),
) -> run_schemas.MessageResponse:
    useremail, _display_name, _role_name = user_data
    task_id = request.task_id
    model_name = request.model_name
    project_name = request.project_name
    with master_connection() as cursor:
        status = run_methods.restore_db(cursor, task_id, useremail, model_name, project_name)
    return run_schemas.MessageResponse(message=status)


@router.post("/get-diff", response_model=run_schemas.MessageResponse)
def get_diff(
    request: run_schemas.taskDetailsRequest,
    user_data: tuple = Depends(_get_user_from_token),
) -> run_schemas.MessageResponse:
    useremail, _display_name, _role_name = user_data
    task_id = request.task_id
    model_name = request.model_name
    project_name = request.project_name
    with master_connection() as cursor:
        status = run_methods.get_diff(cursor, task_id, useremail, model_name, project_name)
    return run_schemas.MessageResponse(message=status)
