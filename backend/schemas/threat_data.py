from pydantic import BaseModel
from typing import List, Dict, Any, Optional, Literal
from datetime import datetime

class ThreatDataBase(BaseModel):
    country: str
    attacks: int
    deepfakes: int
    severity: Literal["low", "medium", "high", "critical"]
    coordinates: List[float]  # [longitude, latitude]
    attack_types: Optional[Dict[str, int]] = None

class ThreatDataCreate(ThreatDataBase):
    last_attack: Optional[datetime] = None

class ThreatDataUpdate(BaseModel):
    attacks: Optional[int] = None
    deepfakes: Optional[int] = None
    severity: Optional[Literal["low", "medium", "high", "critical"]] = None
    attack_types: Optional[Dict[str, int]] = None
    last_attack: Optional[datetime] = None

class ThreatDataInDB(ThreatDataBase):
    id: int
    last_attack: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ThreatData(ThreatDataInDB):
    pass

class ThreatDataResponse(BaseModel):
    threat_data: list[ThreatData]
    total: int
    page: int
    size: int

class ThreatRadarData(BaseModel):
    category: str
    current: int
    previous: int

class ThreatRadarResponse(BaseModel):
    radar_data: List[ThreatRadarData]
    total_threats: int
    threat_change_percentage: float
