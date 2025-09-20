from pydantic import BaseModel
from typing import Optional, Dict, Any, Literal
from datetime import datetime

class DeepfakeDetectionBase(BaseModel):
    file_name: str
    file_path: str
    file_type: Literal["video", "image", "audio"]
    file_size: int
    deepfake_score: float
    confidence: float
    detection_method: str
    analysis_results: Optional[Dict[str, Any]] = None

class DeepfakeDetectionCreate(DeepfakeDetectionBase):
    user_id: Optional[int] = None

class DeepfakeDetectionUpdate(BaseModel):
    is_verified: Optional[bool] = None
    verified_by: Optional[int] = None
    verification_notes: Optional[str] = None

class DeepfakeDetectionInDB(DeepfakeDetectionBase):
    id: int
    user_id: Optional[int] = None
    is_verified: bool
    verified_by: Optional[int] = None
    verification_notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class DeepfakeDetection(DeepfakeDetectionInDB):
    pass

class DeepfakeDetectionResponse(BaseModel):
    detections: list[DeepfakeDetection]
    total: int
    page: int
    size: int

class DeepfakeAnalysisRequest(BaseModel):
    file_content: bytes
    file_name: str
    file_type: Literal["video", "image", "audio"]

class DeepfakeAnalysisResponse(BaseModel):
    deepfake_score: float
    confidence: float
    detection_method: str
    analysis_results: Dict[str, Any]
    is_deepfake: bool
    risk_level: Literal["low", "medium", "high", "critical"]
