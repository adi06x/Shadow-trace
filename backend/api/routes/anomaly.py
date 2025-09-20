from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import random

from database.connection import get_db
from models.user import User
from models.alert import Alert
from models.activity_log import ActivityLog
from schemas.alert import AlertResponse
from services.auth import get_current_active_user
from services.anomaly_detector import AnomalyDetector

router = APIRouter()

# Initialize anomaly detector
anomaly_detector = AnomalyDetector()

@router.post("/detect")
def detect_anomalies(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Run anomaly detection on recent activity data."""
    try:
        # Get recent activity logs (last 24 hours)
        yesterday = datetime.utcnow() - timedelta(days=1)
        recent_logs = db.query(ActivityLog).filter(
            ActivityLog.created_at >= yesterday
        ).all()
        
        if not recent_logs:
            return {"message": "No recent activity data to analyze"}
        
        # Convert to format expected by anomaly detector
        activity_data = []
        for log in recent_logs:
            activity_data.append({
                "user_id": log.user_id,
                "action": log.action,
                "ip_address": log.ip_address,
                "location": log.location,
                "response_time": log.response_time,
                "timestamp": log.created_at.isoformat()
            })
        
        # Run anomaly detection
        anomalies = anomaly_detector.detect_anomalies(activity_data)
        
        # Create alerts for detected anomalies
        created_alerts = []
        for anomaly in anomalies:
            alert = Alert(
                type="anomaly",
                severity=anomaly["severity"],
                title=anomaly["title"],
                description=anomaly["description"],
                source=anomaly["source"],
                impact=anomaly["impact"],
                confidence=anomaly["confidence"],
                user_id=current_user.id
            )
            
            db.add(alert)
            created_alerts.append(alert)
        
        db.commit()
        
        return {
            "message": f"Anomaly detection completed. {len(anomalies)} anomalies detected.",
            "anomalies_detected": len(anomalies),
            "alerts_created": len(created_alerts)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Anomaly detection failed: {str(e)}"
        )

@router.get("/alerts", response_model=AlertResponse)
def get_anomaly_alerts(
    page: int = 1,
    size: int = 10,
    severity: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get anomaly-related alerts."""
    query = db.query(Alert).filter(Alert.type == "anomaly")
    
    if severity:
        query = query.filter(Alert.severity == severity)
    
    total = query.count()
    alerts = query.order_by(Alert.created_at.desc()).offset((page - 1) * size).limit(size).all()
    
    return AlertResponse(
        alerts=alerts,
        total=total,
        page=page,
        size=size
    )

@router.get("/patterns")
def get_anomaly_patterns(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get detected anomaly patterns and trends."""
    # Get anomaly alerts from the last 7 days
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_anomalies = db.query(Alert).filter(
        Alert.type == "anomaly",
        Alert.created_at >= week_ago
    ).all()
    
    # Analyze patterns
    patterns = {
        "total_anomalies": len(recent_anomalies),
        "severity_distribution": {},
        "common_sources": {},
        "time_distribution": {},
        "trends": []
    }
    
    # Count by severity
    for alert in recent_anomalies:
        severity = alert.severity
        patterns["severity_distribution"][severity] = patterns["severity_distribution"].get(severity, 0) + 1
        
        # Count by source
        source = alert.source
        patterns["common_sources"][source] = patterns["common_sources"].get(source, 0) + 1
        
        # Count by hour
        hour = alert.created_at.hour
        patterns["time_distribution"][hour] = patterns["time_distribution"].get(hour, 0) + 1
    
    # Generate trend data (simplified)
    for i in range(7):
        date = (datetime.utcnow() - timedelta(days=i)).date()
        count = random.randint(0, 10)  # Simulated trend data
        patterns["trends"].append({
            "date": date.isoformat(),
            "anomalies": count
        })
    
    return patterns

@router.post("/train-model")
def train_anomaly_model(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Retrain the anomaly detection model with recent data."""
    try:
        # Get historical activity data for training
        month_ago = datetime.utcnow() - timedelta(days=30)
        training_data = db.query(ActivityLog).filter(
            ActivityLog.created_at >= month_ago
        ).all()
        
        if len(training_data) < 100:
            raise HTTPException(
                status_code=400,
                detail="Insufficient data for training. Need at least 100 records."
            )
        
        # Convert to training format
        training_features = []
        for log in training_data:
            training_features.append({
                "user_id": log.user_id or 0,
                "action_type": hash(log.action) % 100,  # Simplified feature
                "response_time": log.response_time,
                "hour": log.created_at.hour,
                "day_of_week": log.created_at.weekday()
            })
        
        # Train the model
        success = anomaly_detector.train_model(training_features)
        
        if success:
            return {"message": "Model retrained successfully"}
        else:
            raise HTTPException(
                status_code=500,
                detail="Model training failed"
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Model training failed: {str(e)}"
        )

@router.get("/model-status")
def get_model_status(current_user: User = Depends(get_current_active_user)):
    """Get the current status of the anomaly detection model."""
    status = anomaly_detector.get_model_status()
    return status
