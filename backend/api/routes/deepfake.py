from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import uuid
import random
from datetime import datetime

from database.connection import get_db
from models.user import User
from models.deepfake_detection import DeepfakeDetection
from schemas.deepfake_detection import (
    DeepfakeDetectionResponse, 
    DeepfakeAnalysisResponse,
    DeepfakeDetectionCreate
)
from services.auth import get_current_active_user
from services.deepfake_detector import DeepfakeDetector

router = APIRouter()

# Initialize deepfake detector
detector = DeepfakeDetector()

@router.post("/analyze", response_model=DeepfakeAnalysisResponse)
async def analyze_media(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Analyze uploaded media for deepfake detection."""
    
    # Validate file type
    allowed_types = ["video/mp4", "video/avi", "video/mov", "image/jpeg", "image/png", "image/jpg"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Please upload video (mp4, avi, mov) or image (jpeg, png) files."
        )
    
    # Validate file size (max 100MB)
    max_size = 100 * 1024 * 1024  # 100MB
    file_content = await file.read()
    if len(file_content) > max_size:
        raise HTTPException(
            status_code=400,
            detail="File too large. Maximum size is 100MB."
        )
    
    try:
        # Perform deepfake analysis
        analysis_result = detector.analyze_media(file_content, file.content_type)
        
        # Determine file type
        file_type = "video" if file.content_type.startswith("video/") else "image"
        
        # Save detection record to database
        detection_record = DeepfakeDetection(
            user_id=current_user.id,
            file_name=file.filename,
            file_path=f"uploads/{uuid.uuid4()}_{file.filename}",
            file_type=file_type,
            file_size=len(file_content),
            deepfake_score=analysis_result["deepfake_score"],
            confidence=analysis_result["confidence"],
            detection_method=analysis_result["detection_method"],
            analysis_results=analysis_result["analysis_results"]
        )
        
        db.add(detection_record)
        db.commit()
        db.refresh(detection_record)
        
        return DeepfakeAnalysisResponse(
            deepfake_score=analysis_result["deepfake_score"],
            confidence=analysis_result["confidence"],
            detection_method=analysis_result["detection_method"],
            analysis_results=analysis_result["analysis_results"],
            is_deepfake=analysis_result["is_deepfake"],
            risk_level=analysis_result["risk_level"]
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )

@router.get("/detections", response_model=DeepfakeDetectionResponse)
def get_detections(
    page: int = 1,
    size: int = 10,
    verified_only: bool = False,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get paginated deepfake detection results."""
    query = db.query(DeepfakeDetection)
    
    if verified_only:
        query = query.filter(DeepfakeDetection.is_verified == True)
    
    total = query.count()
    detections = query.order_by(DeepfakeDetection.created_at.desc()).offset((page - 1) * size).limit(size).all()
    
    return DeepfakeDetectionResponse(
        detections=detections,
        total=total,
        page=page,
        size=size
    )

@router.put("/detections/{detection_id}/verify")
def verify_detection(
    detection_id: int,
    is_verified: bool = Form(...),
    verification_notes: Optional[str] = Form(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Verify a deepfake detection result."""
    detection = db.query(DeepfakeDetection).filter(DeepfakeDetection.id == detection_id).first()
    
    if not detection:
        raise HTTPException(status_code=404, detail="Detection not found")
    
    detection.is_verified = is_verified
    detection.verified_by = current_user.id
    detection.verification_notes = verification_notes
    
    db.commit()
    
    return {"message": "Detection verification updated successfully"}

@router.get("/stats")
def get_deepfake_stats(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Get deepfake detection statistics."""
    total_detections = db.query(DeepfakeDetection).count()
    verified_detections = db.query(DeepfakeDetection).filter(DeepfakeDetection.is_verified == True).count()
    high_risk_detections = db.query(DeepfakeDetection).filter(DeepfakeDetection.deepfake_score >= 0.8).count()
    
    # Get detections by type
    video_detections = db.query(DeepfakeDetection).filter(DeepfakeDetection.file_type == "video").count()
    image_detections = db.query(DeepfakeDetection).filter(DeepfakeDetection.file_type == "image").count()
    
    return {
        "total_detections": total_detections,
        "verified_detections": verified_detections,
        "high_risk_detections": high_risk_detections,
        "video_detections": video_detections,
        "image_detections": image_detections,
        "verification_rate": (verified_detections / total_detections * 100) if total_detections > 0 else 0
    }
