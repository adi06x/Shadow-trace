from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime

class AlertBase(BaseModel):
    type: Literal["deepfake", "anomaly", "threat", "security"]
    severity: Literal["low", "medium", "high", "critical"]
    title: str
    description: str
    source: str
    impact: str
    confidence: float

class AlertCreate(AlertBase):
    pass

class AlertUpdate(BaseModel):
    status: Optional[Literal["active", "investigating", "resolved"]] = None
    resolved_at: Optional[datetime] = None

class AlertInDB(AlertBase):
    id: int
    status: str
    user_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class Alert(AlertInDB):
    pass

class AlertResponse(BaseModel):
    alerts: list[Alert]
    total: int
    page: int
    size: int
