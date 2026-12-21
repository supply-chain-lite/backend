from pydantic import BaseModel, model_validator


class TaskBaseModel(BaseModel):
    model_name: str
    project_name: str


class ListTasksRequest(TaskBaseModel):
    pass


class TaskParams(BaseModel):
    ParameterName: str
    ParameterValue: str | int | float | bool | None | list
    ParameterType: str = "TEXT"
    ParameterValues: list | None = None


class TaskDetails(BaseModel):
    task_code: int
    task_name: str
    task_params: list[TaskParams]


class ListTasksResponse(BaseModel):
    tasks: list[TaskDetails]


class TaskParamValues(BaseModel):
    ParameterName: str
    ParameterValue: str | int | float | bool | None | list


class runTaskRequest(TaskBaseModel):
    task_code: int
    task_params: list[TaskParamValues]

    @model_validator(mode="before")
    @classmethod
    def reject_task_type(cls, data):
        if isinstance(data, dict):
            params = data.get("task_params")
            if "task_type" in data or (
                isinstance(params, list) and any(isinstance(p, dict) and "task_type" in p for p in params)
            ):
                raise ValueError("Task type is controlled by the task registry")
        return data


class MessageResponse(BaseModel):
    message: str


class TaskStatusResponse(MessageResponse):
    task_type: str


class runningTaskInfo(TaskBaseModel):
    task_type: str
    task_id: int
    task_name: str


class runningTasksResponse(BaseModel):
    running_tasks: list[runningTaskInfo]


class taskStatusRequest(BaseModel):
    task_id: int


class taskDetailsRequest(TaskBaseModel):
    task_id: int
    model_name: str
    project_name: str


class taskDetailsResponse(BaseModel):
    task_type: str
    task_name: str
    task_display_name: str
    task_code: int
    submitted_by: str
    status: str
    start_time: str
    end_time: str | None
    log: str
    output: dict | None = None
    input: dict | None = None
