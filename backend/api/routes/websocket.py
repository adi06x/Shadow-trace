from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import json
import asyncio
import random
from datetime import datetime, timedelta

from database.connection import get_db
from models.alert import Alert
from models.activity_log import ActivityLog
from models.threat_data import ThreatData

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_data: Dict[WebSocket, Dict[str, Any]] = {}

    async def connect(self, websocket: WebSocket, connection_type: str = "dashboard"):
        await websocket.accept()
        self.active_connections.append(websocket)
        self.connection_data[websocket] = {
            "type": connection_type,
            "connected_at": datetime.utcnow()
        }

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.connection_data:
            del self.connection_data[websocket]

    async def send_personal_message(self, message: str, websocket: WebSocket):
        try:
            await websocket.send_text(message)
        except:
            self.disconnect(websocket)

    async def broadcast(self, message: str, connection_type: str = None):
        disconnected = []
        for websocket in self.active_connections:
            try:
                if connection_type is None or self.connection_data.get(websocket, {}).get("type") == connection_type:
                    await websocket.send_text(message)
            except:
                disconnected.append(websocket)
        
        # Clean up disconnected connections
        for websocket in disconnected:
            self.disconnect(websocket)

manager = ConnectionManager()

@router.websocket("/dashboard")
async def websocket_dashboard(websocket: WebSocket):
    """WebSocket endpoint for real-time dashboard data."""
    await manager.connect(websocket, "dashboard")
    
    try:
        while True:
            # Generate real-time data
            data = {
                "type": "dashboard_update",
                "timestamp": datetime.utcnow().isoformat(),
                "data": {
                    "threats": {
                        "active": random.randint(100, 500),
                        "deepfakes": random.randint(10, 50),
                        "anomalies": random.randint(20, 100)
                    },
                    "alerts": {
                        "new": random.randint(0, 5),
                        "critical": random.randint(0, 2)
                    },
                    "activity": {
                        "events_per_minute": random.randint(10, 100),
                        "unique_users": random.randint(5, 50)
                    }
                }
            }
            
            await manager.send_personal_message(json.dumps(data), websocket)
            await asyncio.sleep(5)  # Send updates every 5 seconds
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@router.websocket("/alerts")
async def websocket_alerts(websocket: WebSocket):
    """WebSocket endpoint for real-time alert notifications."""
    await manager.connect(websocket, "alerts")
    
    try:
        while True:
            # Simulate new alerts
            if random.random() < 0.3:  # 30% chance of new alert
                alert_types = ["deepfake", "anomaly", "threat", "security"]
                severities = ["low", "medium", "high", "critical"]
                
                alert_data = {
                    "type": "new_alert",
                    "timestamp": datetime.utcnow().isoformat(),
                    "data": {
                        "id": random.randint(1000, 9999),
                        "alert_type": random.choice(alert_types),
                        "severity": random.choice(severities),
                        "title": f"New {random.choice(alert_types)} detected",
                        "description": f"Suspicious activity detected from {random.choice(['Russia', 'China', 'Unknown'])}",
                        "confidence": round(random.uniform(0.6, 0.95), 2),
                        "source": random.choice(["Russia", "China", "North Korea", "Unknown"]),
                        "impact": "Potential security risk detected"
                    }
                }
                
                await manager.send_personal_message(json.dumps(alert_data), websocket)
            
            await asyncio.sleep(10)  # Check for new alerts every 10 seconds
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@router.websocket("/threat-radar")
async def websocket_threat_radar(websocket: WebSocket):
    """WebSocket endpoint for real-time threat radar data."""
    await manager.connect(websocket, "threat_radar")
    
    try:
        while True:
            # Generate threat radar data
            categories = [
                "DDoS Attacks", "Deepfake Media", "Suspicious Logins", "Data Exfiltration",
                "Malware Detection", "Social Engineering", "Insider Threats", "Zero-day Exploits"
            ]
            
            radar_data = []
            for category in categories:
                current = random.randint(10, 100)
                previous = random.randint(5, 90)
                radar_data.append({
                    "category": category,
                    "current": current,
                    "previous": previous
                })
            
            data = {
                "type": "threat_radar_update",
                "timestamp": datetime.utcnow().isoformat(),
                "data": {
                    "radar_data": radar_data,
                    "total_threats": sum(item["current"] for item in radar_data),
                    "threat_change_percentage": round(random.uniform(-20, 30), 1)
                }
            }
            
            await manager.send_personal_message(json.dumps(data), websocket)
            await asyncio.sleep(3)  # Update every 3 seconds
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@router.websocket("/activity-logs")
async def websocket_activity_logs(websocket: WebSocket):
    """WebSocket endpoint for real-time activity log streaming."""
    await manager.connect(websocket, "activity_logs")
    
    try:
        while True:
            # Simulate new activity logs
            if random.random() < 0.4:  # 40% chance of new activity
                actions = ["Login Attempt", "File Upload", "Data Access", "System Configuration"]
                statuses = ["success", "failed", "blocked"]
                locations = ["New York, US", "London, UK", "Tokyo, Japan", "Berlin, Germany"]
                
                log_data = {
                    "type": "new_activity_log",
                    "timestamp": datetime.utcnow().isoformat(),
                    "data": {
                        "id": random.randint(10000, 99999),
                        "user": f"user{random.randint(1, 100)}@company.com",
                        "action": random.choice(actions),
                        "resource": f"/api/{random.choice(['auth', 'files', 'data', 'system'])}/endpoint",
                        "ip_address": f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}",
                        "location": random.choice(locations),
                        "status": random.choice(statuses),
                        "severity": random.choice(["low", "medium", "high", "critical"]),
                        "response_time": round(random.uniform(50, 2000), 2)
                    }
                }
                
                await manager.send_personal_message(json.dumps(log_data), websocket)
            
            await asyncio.sleep(2)  # Check for new activity every 2 seconds
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@router.get("/connections")
async def get_connection_status():
    """Get current WebSocket connection status."""
    return {
        "active_connections": len(manager.active_connections),
        "connection_types": {
            "dashboard": len([c for c in manager.connection_data.values() if c["type"] == "dashboard"]),
            "alerts": len([c for c in manager.connection_data.values() if c["type"] == "alerts"]),
            "threat_radar": len([c for c in manager.connection_data.values() if c["type"] == "threat_radar"]),
            "activity_logs": len([c for c in manager.connection_data.values() if c["type"] == "activity_logs"])
        }
    }
