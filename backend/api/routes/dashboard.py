from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime, timedelta
import random

from database.connection import get_db
from models.user import User
from models.alert import Alert
from models.activity_log import ActivityLog
from models.threat_data import ThreatData
from schemas.alert import AlertResponse
from schemas.activity_log import ActivityLogResponse
from schemas.threat_data import ThreatRadarResponse, ThreatRadarData
from services.auth import get_current_active_user

router = APIRouter()

@router.get("/stats")
def get_dashboard_stats(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Get dashboard statistics."""
    # Get counts from database
    total_alerts = db.query(Alert).count()
    active_alerts = db.query(Alert).filter(Alert.status == "active").count()
    total_activity_logs = db.query(ActivityLog).count()
    total_threats = db.query(func.sum(ThreatData.attacks)).scalar() or 0
    
    # Get recent activity (last 24 hours)
    yesterday = datetime.utcnow() - timedelta(days=1)
    recent_alerts = db.query(Alert).filter(Alert.created_at >= yesterday).count()
    recent_activity = db.query(ActivityLog).filter(ActivityLog.created_at >= yesterday).count()
    
    # Calculate changes (simplified for demo)
    alert_change = random.randint(-10, 20)
    activity_change = random.randint(-5, 15)
    threat_change = random.randint(-8, 12)
    
    return {
        "alerts": {
            "total": total_alerts,
            "active": active_alerts,
            "recent": recent_alerts,
            "change": alert_change
        },
        "activity": {
            "total": total_activity_logs,
            "recent": recent_activity,
            "change": activity_change
        },
        "threats": {
            "total": total_threats,
            "change": threat_change
        },
        "deepfakes": {
            "detected": random.randint(50, 200),
            "change": random.randint(-5, 25)
        }
    }

@router.get("/alerts", response_model=AlertResponse)
def get_alerts(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get paginated alerts with optional filtering."""
    query = db.query(Alert)
    
    if status:
        query = query.filter(Alert.status == status)
    if severity:
        query = query.filter(Alert.severity == severity)
    
    total = query.count()
    alerts = query.order_by(desc(Alert.created_at)).offset((page - 1) * size).limit(size).all()
    
    return AlertResponse(
        alerts=alerts,
        total=total,
        page=page,
        size=size
    )

@router.get("/activity-logs", response_model=ActivityLogResponse)
def get_activity_logs(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get paginated activity logs with optional filtering."""
    query = db.query(ActivityLog)
    
    if status:
        query = query.filter(ActivityLog.status == status)
    if severity:
        query = query.filter(ActivityLog.severity == severity)
    if search:
        query = query.filter(
            ActivityLog.action.ilike(f"%{search}%") |
            ActivityLog.resource.ilike(f"%{search}%") |
            ActivityLog.location.ilike(f"%{search}%")
        )
    
    total = query.count()
    logs = query.order_by(desc(ActivityLog.created_at)).offset((page - 1) * size).limit(size).all()
    
    return ActivityLogResponse(
        logs=logs,
        total=total,
        page=page,
        size=size
    )

@router.get("/threat-radar", response_model=ThreatRadarResponse)
def get_threat_radar_data(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Get threat radar data for visualization."""
    # Generate radar data for different threat categories
    categories = [
        "DDoS Attacks", "Deepfake Media", "Suspicious Logins", "Data Exfiltration",
        "Malware Detection", "Social Engineering", "Insider Threats", "Zero-day Exploits"
    ]
    
    radar_data = []
    total_current = 0
    total_previous = 0
    
    for category in categories:
        current = random.randint(10, 100)
        previous = random.randint(5, 90)
        radar_data.append(ThreatRadarData(
            category=category,
            current=current,
            previous=previous
        ))
        total_current += current
        total_previous += previous
    
    threat_change_percentage = ((total_current - total_previous) / total_previous * 100) if total_previous > 0 else 0
    
    return ThreatRadarResponse(
        radar_data=radar_data,
        total_threats=total_current,
        threat_change_percentage=round(threat_change_percentage, 1)
    )

@router.get("/world-map")
def get_world_map_data(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    """Get world map data for attack sources visualization."""
    # Get threat data from database or generate sample data
    threat_data = db.query(ThreatData).all()
    
    if not threat_data:
        # Generate sample data if none exists
        countries = [
            {"name": "United States", "coords": [-95.7129, 37.0902]},
            {"name": "China", "coords": [104.1954, 35.8617]},
            {"name": "Russia", "coords": [105.3188, 61.5240]},
            {"name": "Germany", "coords": [10.4515, 51.1657]},
            {"name": "Brazil", "coords": [-51.9253, -14.2350]},
            {"name": "India", "coords": [78.9629, 20.5937]},
            {"name": "Japan", "coords": [138.2529, 36.2048]},
            {"name": "United Kingdom", "coords": [-3.4360, 55.3781]},
        ]
        
        threat_data = []
        for country in countries:
            attacks = random.randint(10, 500)
            deepfakes = random.randint(1, int(attacks * 0.3))
            severity = random.choice(["low", "medium", "high", "critical"])
            
            threat_data.append({
                "country": country["name"],
                "attacks": attacks,
                "deepfakes": deepfakes,
                "severity": severity,
                "coordinates": country["coords"],
                "last_attack": datetime.utcnow() - timedelta(days=random.randint(0, 7))
            })
    
    return {
        "threat_data": threat_data,
        "total_attacks": sum(td.attacks if hasattr(td, 'attacks') else td.get('attacks', 0) for td in threat_data),
        "total_deepfakes": sum(td.deepfakes if hasattr(td, 'deepfakes') else td.get('deepfakes', 0) for td in threat_data)
    }
