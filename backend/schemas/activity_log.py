from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime

class ActivityLogBase(BaseModel):
    action: str
    resource: str
    ip_address: str
    location: str
    status: Literal["success", "failed", "blocked"]
    severity: Literal["low", "medium", "high", "critical"]
    details: Optional[str] = None
    response_time: float
    user_agent: Optional[str] = None

class ActivityLogCreate(ActivityLogBase):
    user_id: Optional[int] = None

class ActivityLogInDB(ActivityLogBase):
    id: int
    user_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ActivityLog(ActivityLogInDB):
    pass

class ActivityLogResponse(BaseModel):
    logs: list[ActivityLog]
    total: int
    page: int
    size: int
