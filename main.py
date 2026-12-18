
from fastapi import FastAPI
from pydantic import BaseModel, Field, model_validator
from enum import Enum
from typing import Optional
from datetime import date


# =====================================
# 1. FASTAPI APPLICATION
# =====================================

app = FastAPI(
    title="Task Creation API",
    description="Task API with Pydantic validation",
    version="1.0"
)


# =====================================
# 2. PRIORITY ENUM
# =====================================

class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"


# =====================================
# 3. TASK STATUS ENUM
# =====================================

class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


# =====================================
# 4. TASK CREATE REQUEST MODEL
# =====================================

class TaskCreateRequest(BaseModel):

    # Title validation
    title: str = Field(
        min_length=3,
        max_length=100
    )

    # Description validation
    description: Optional[str] = Field(
        default=None,
        max_length=500
    )

    # Estimated hours validation
    estimated_hours: float = Field(
        ge=0,
        le=100
    )

    # Task code pattern validation
    task_code: str = Field(
        pattern=r"^TSK-\d{3}$"
    )

    # Enum validation
    priority: Priority
    status: TaskStatus

    # Date fields
    start_date: date
    due_date: date

    # =================================
    # 5. MODEL VALIDATOR
    # =================================

    @model_validator(mode="after")
    def check_dates(self):

        if self.due_date < self.start_date:
            raise ValueError(
                "due_date cannot be earlier than start_date"
            )

        return self


# =====================================
# 6. HOME ENDPOINT
# =====================================

@app.get("/")
def home():
    return {
        "message": "Welcome to Task Creation API"
    }


# =====================================
# 7. GET TASK OPTIONS ENDPOINT
# =====================================

@app.get("/tasks/options")
def get_task_options():

    return {
        "priorities": [
            item.value for item in Priority
        ],

        "statuses": [
            item.value for item in TaskStatus
        ]
    }


# =====================================
# 8. POST TASK ENDPOINT
# =====================================

@app.post("/tasks")
def create_task(task: TaskCreateRequest):

    return {
        "message": "Task created successfully!",
        "task": task.model_dump()
    }

