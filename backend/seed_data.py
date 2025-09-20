#!/usr/bin/env python3
"""
Data seeding script for ShadowTrace database.
This script populates the database with sample data for demonstration purposes.
"""

import asyncio
import random
from datetime import datetime, timedelta
from sqlalchemy.orm import sessionmaker
from database.connection import engine, Base
from models.user import User
from models.alert import Alert
from models.activity_log import ActivityLog
from models.threat_data import ThreatData
from models.deepfake_detection import DeepfakeDetection
from services.auth import get_password_hash

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_sample_users():
    """Create sample users."""
    users = [
        {
            "email": "admin@shadowtrace.com",
            "username": "admin",
            "full_name": "System Administrator",
            "password": "admin123",
            "is_admin": True
        },
        {
            "email": "analyst@shadowtrace.com", 
            "username": "analyst",
            "full_name": "Security Analyst",
            "password": "analyst123",
            "is_admin": False
        },
        {
            "email": "john.doe@company.com",
            "username": "john.doe",
            "full_name": "John Doe",
            "password": "password123",
            "is_admin": False
        },
        {
            "email": "jane.smith@company.com",
            "username": "jane.smith", 
            "full_name": "Jane Smith",
            "password": "password123",
            "is_admin": False
        }
    ]
    
    return users

def create_sample_alerts():
    """Create sample alerts."""
    alert_templates = [
        {
            "type": "deepfake",
            "severity": "high",
            "title": "Suspicious Video Upload Detected",
            "description": "High-confidence deepfake detection in uploaded video content. AI analysis indicates synthetic manipulation.",
            "source": "Russia",
            "impact": "Potential misinformation campaign detected",
            "confidence": 0.94
        },
        {
            "type": "anomaly",
            "severity": "medium", 
            "title": "Unusual User Behavior Pattern",
            "description": "User accessed system at unusual hours from new geographic location.",
            "source": "China",
            "impact": "Potential unauthorized access attempt",
            "confidence": 0.78
        },
        {
            "type": "threat",
            "severity": "critical",
            "title": "Potential DDoS Attack",
            "description": "Large volume of requests detected from multiple IPs. Potential DDoS attack in progress.",
            "source": "Unknown",
            "impact": "Service availability at risk",
            "confidence": 0.89
        },
        {
            "type": "security",
            "severity": "high",
            "title": "Unauthorized Access Attempt",
            "description": "Attempt to access restricted system resources detected.",
            "source": "North Korea",
            "impact": "Potential data breach attempt",
            "confidence": 0.85
        }
    ]
    
    alerts = []
    for i in range(50):
        template = random.choice(alert_templates)
        alert = {
            "type": template["type"],
            "severity": template["severity"],
            "title": f"{template['title']} #{i+1}",
            "description": template["description"],
            "source": template["source"],
            "impact": template["impact"],
            "confidence": round(template["confidence"] + random.uniform(-0.1, 0.1), 2),
            "status": random.choice(["active", "investigating", "resolved"]),
            "created_at": datetime.utcnow() - timedelta(days=random.randint(0, 30))
        }
        alerts.append(alert)
    
    return alerts

def create_sample_activity_logs():
    """Create sample activity logs."""
    actions = [
        "Login Attempt", "File Upload", "Data Access", "System Configuration",
        "Deepfake Detection", "Threat Analysis", "Report Generation", "User Management"
    ]
    
    resources = [
        "/api/auth/login", "/api/files/upload", "/api/data/export", "/api/system/config",
        "/api/deepfake/analyze", "/api/threats/scan", "/api/reports/generate", "/api/users/manage"
    ]
    
    locations = [
        "New York, US", "London, UK", "Tokyo, Japan", "Berlin, Germany",
        "Sydney, Australia", "Toronto, Canada", "Paris, France", "Moscow, Russia"
    ]
    
    statuses = ["success", "failed", "blocked"]
    severities = ["low", "medium", "high", "critical"]
    
    logs = []
    for i in range(200):
        action = random.choice(actions)
        log = {
            "action": action,
            "resource": random.choice(resources),
            "ip_address": f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}",
            "location": random.choice(locations),
            "status": random.choice(statuses),
            "severity": random.choice(severities),
            "details": f"User performed {action.lower()} operation",
            "response_time": round(random.uniform(50, 2000), 2),
            "user_agent": f"Mozilla/5.0 (compatible; UserAgent/{i})",
            "created_at": datetime.utcnow() - timedelta(hours=random.randint(0, 24*7))
        }
        logs.append(log)
    
    return logs

def create_sample_threat_data():
    """Create sample threat data for world map."""
    countries = [
        {"name": "United States", "coords": [-95.7129, 37.0902]},
        {"name": "China", "coords": [104.1954, 35.8617]},
        {"name": "Russia", "coords": [105.3188, 61.5240]},
        {"name": "Germany", "coords": [10.4515, 51.1657]},
        {"name": "Brazil", "coords": [-51.9253, -14.2350]},
        {"name": "India", "coords": [78.9629, 20.5937]},
        {"name": "Japan", "coords": [138.2529, 36.2048]},
        {"name": "United Kingdom", "coords": [-3.4360, 55.3781]},
        {"name": "France", "coords": [2.2137, 46.2276]},
        {"name": "Canada", "coords": [-106.3468, 56.1304]},
        {"name": "Australia", "coords": [133.7751, -25.2744]},
        {"name": "South Korea", "coords": [127.7669, 35.9078]},
        {"name": "Iran", "coords": [53.6880, 32.4279]},
        {"name": "North Korea", "coords": [127.5101, 40.3399]},
        {"name": "Israel", "coords": [34.8516, 31.0461]}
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
            "attack_types": {
                "ddos": random.randint(0, 50),
                "malware": random.randint(0, 30),
                "phishing": random.randint(0, 40),
                "brute_force": random.randint(0, 20)
            },
            "last_attack": datetime.utcnow() - timedelta(days=random.randint(0, 7))
        })
    
    return threat_data

def create_sample_deepfake_detections():
    """Create sample deepfake detection records."""
    file_types = ["video", "image"]
    detection_methods = [
        "Facial Landmark Analysis",
        "Temporal Inconsistency Detection", 
        "Audio-Visual Synchronization",
        "Deep Learning Classification"
    ]
    
    detections = []
    for i in range(30):
        file_type = random.choice(file_types)
        deepfake_score = round(random.uniform(0.1, 0.95), 3)
        confidence = round(random.uniform(0.7, 0.98), 3)
        
        detection = {
            "file_name": f"sample_{i+1}.{'mp4' if file_type == 'video' else 'jpg'}",
            "file_path": f"uploads/sample_{i+1}.{'mp4' if file_type == 'video' else 'jpg'}",
            "file_type": file_type,
            "file_size": random.randint(1024*1024, 50*1024*1024),  # 1MB to 50MB
            "deepfake_score": deepfake_score,
            "confidence": confidence,
            "detection_method": random.choice(detection_methods),
            "analysis_results": {
                "facial_analysis": {
                    "face_detected": True,
                    "facial_landmarks_confidence": round(random.uniform(0.6, 0.95), 3)
                },
                "temporal_analysis": {
                    "frame_consistency": round(random.uniform(0.5, 0.95), 3)
                } if file_type == "video" else {},
                "processing_time_ms": random.randint(500, 3000)
            },
            "is_verified": random.choice([True, False]),
            "created_at": datetime.utcnow() - timedelta(days=random.randint(0, 14))
        }
        detections.append(detection)
    
    return detections

async def seed_database():
    """Seed the database with sample data."""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Create users
        print("Creating sample users...")
        users_data = create_sample_users()
        users = []
        for user_data in users_data:
            user = User(
                email=user_data["email"],
                username=user_data["username"],
                full_name=user_data["full_name"],
                hashed_password=get_password_hash(user_data["password"]),
                is_admin=user_data["is_admin"]
            )
            db.add(user)
            users.append(user)
        db.commit()
        print(f"Created {len(users)} users")
        
        # Create alerts
        print("Creating sample alerts...")
        alerts_data = create_sample_alerts()
        for alert_data in alerts_data:
            alert = Alert(**alert_data)
            db.add(alert)
        db.commit()
        print(f"Created {len(alerts_data)} alerts")
        
        # Create activity logs
        print("Creating sample activity logs...")
        logs_data = create_sample_activity_logs()
        for log_data in logs_data:
            log = ActivityLog(**log_data)
            db.add(log)
        db.commit()
        print(f"Created {len(logs_data)} activity logs")
        
        # Create threat data
        print("Creating sample threat data...")
        threat_data = create_sample_threat_data()
        for threat in threat_data:
            threat_record = ThreatData(**threat)
            db.add(threat_record)
        db.commit()
        print(f"Created {len(threat_data)} threat data records")
        
        # Create deepfake detections
        print("Creating sample deepfake detections...")
        detections_data = create_sample_deepfake_detections()
        for detection_data in detections_data:
            detection = DeepfakeDetection(**detection_data)
            db.add(detection)
        db.commit()
        print(f"Created {len(detections_data)} deepfake detections")
        
        print("Database seeding completed successfully!")
        
    except Exception as e:
        print(f"Error seeding database: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(seed_database())
