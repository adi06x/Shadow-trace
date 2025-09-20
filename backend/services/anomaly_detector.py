import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import DBSCAN
from typing import List, Dict, Any, Optional
import random
import json
from datetime import datetime, timedelta

class AnomalyDetector:
    """
    Anomaly detection service using machine learning algorithms.
    This implementation uses Isolation Forest and DBSCAN for anomaly detection.
    """
    
    def __init__(self):
        self.isolation_forest = IsolationForest(
            contamination=0.1,  # Expected proportion of anomalies
            random_state=42
        )
        self.scaler = StandardScaler()
        self.dbscan = DBSCAN(eps=0.5, min_samples=5)
        self.is_trained = False
        self.training_data = []
        self.feature_names = [
            'user_id', 'action_type', 'response_time', 'hour', 'day_of_week'
        ]
    
    def detect_anomalies(self, activity_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect anomalies in activity data.
        
        Args:
            activity_data: List of activity records
            
        Returns:
            List of detected anomalies
        """
        if not activity_data:
            return []
        
        try:
            # Convert data to feature matrix
            features = self._prepare_features(activity_data)
            
            if len(features) < 5:  # Need minimum data for detection
                return []
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Detect anomalies using Isolation Forest
            anomaly_scores = self.isolation_forest.fit_predict(features_scaled)
            anomaly_indices = np.where(anomaly_scores == -1)[0]
            
            # Generate anomaly reports
            anomalies = []
            for idx in anomaly_indices:
                if idx < len(activity_data):
                    anomaly = self._create_anomaly_report(
                        activity_data[idx], 
                        features[idx],
                        anomaly_scores[idx]
                    )
                    anomalies.append(anomaly)
            
            return anomalies
            
        except Exception as e:
            print(f"Anomaly detection error: {str(e)}")
            return []
    
    def _prepare_features(self, activity_data: List[Dict[str, Any]]) -> np.ndarray:
        """Prepare feature matrix from activity data."""
        features = []
        
        for record in activity_data:
            feature_vector = [
                record.get('user_id', 0) or 0,
                hash(record.get('action', '')) % 100,  # Action type hash
                record.get('response_time', 0),
                datetime.fromisoformat(record.get('timestamp', datetime.now().isoformat())).hour,
                datetime.fromisoformat(record.get('timestamp', datetime.now().isoformat())).weekday()
            ]
            features.append(feature_vector)
        
        return np.array(features)
    
    def _create_anomaly_report(self, activity_record: Dict[str, Any], features: np.ndarray, score: float) -> Dict[str, Any]:
        """Create a detailed anomaly report."""
        
        # Determine anomaly type based on features
        anomaly_type = self._classify_anomaly_type(features, activity_record)
        
        # Generate severity based on score and type
        severity = self._calculate_severity(score, anomaly_type)
        
        # Create report
        report = {
            "anomaly_type": anomaly_type,
            "severity": severity,
            "confidence": min(abs(score) * 2, 1.0),  # Convert to 0-1 scale
            "title": self._generate_title(anomaly_type, activity_record),
            "description": self._generate_description(anomaly_type, activity_record),
            "source": activity_record.get('location', 'Unknown'),
            "impact": self._generate_impact(severity, anomaly_type),
            "timestamp": activity_record.get('timestamp', datetime.now().isoformat()),
            "user_id": activity_record.get('user_id'),
            "ip_address": activity_record.get('ip_address'),
            "action": activity_record.get('action'),
            "response_time": activity_record.get('response_time'),
            "anomaly_score": float(score),
            "features": {
                "user_id": int(features[0]),
                "action_type": int(features[1]),
                "response_time": float(features[2]),
                "hour": int(features[3]),
                "day_of_week": int(features[4])
            }
        }
        
        return report
    
    def _classify_anomaly_type(self, features: np.ndarray, record: Dict[str, Any]) -> str:
        """Classify the type of anomaly based on features."""
        user_id, action_type, response_time, hour, day_of_week = features
        
        # Time-based anomalies
        if hour < 6 or hour > 22:  # Unusual hours
            return "unusual_time_access"
        
        # Response time anomalies
        if response_time > 5000:  # Very slow response
            return "performance_anomaly"
        
        # User behavior anomalies
        if user_id == 0:  # Anonymous user
            return "anonymous_access"
        
        # Action-based anomalies
        action = record.get('action', '').lower()
        if 'admin' in action or 'root' in action:
            return "privilege_escalation"
        elif 'delete' in action or 'remove' in action:
            return "destructive_action"
        elif 'export' in action or 'download' in action:
            return "data_exfiltration"
        
        return "behavioral_anomaly"
    
    def _calculate_severity(self, score: float, anomaly_type: str) -> str:
        """Calculate severity level based on score and type."""
        base_severity = abs(score)
        
        # Adjust based on anomaly type
        type_multipliers = {
            "privilege_escalation": 1.5,
            "data_exfiltration": 1.4,
            "destructive_action": 1.3,
            "unusual_time_access": 1.1,
            "performance_anomaly": 0.9,
            "anonymous_access": 1.2,
            "behavioral_anomaly": 1.0
        }
        
        adjusted_score = base_severity * type_multipliers.get(anomaly_type, 1.0)
        
        if adjusted_score > 0.8:
            return "critical"
        elif adjusted_score > 0.6:
            return "high"
        elif adjusted_score > 0.4:
            return "medium"
        else:
            return "low"
    
    def _generate_title(self, anomaly_type: str, record: Dict[str, Any]) -> str:
        """Generate a descriptive title for the anomaly."""
        titles = {
            "unusual_time_access": f"Unusual access time detected from {record.get('location', 'Unknown')}",
            "performance_anomaly": f"Performance degradation detected - {record.get('response_time', 0)}ms response time",
            "anonymous_access": "Anonymous user access detected",
            "privilege_escalation": f"Potential privilege escalation attempt: {record.get('action', 'Unknown action')}",
            "destructive_action": f"Destructive action detected: {record.get('action', 'Unknown action')}",
            "data_exfiltration": f"Potential data exfiltration: {record.get('action', 'Unknown action')}",
            "behavioral_anomaly": f"Unusual user behavior pattern detected"
        }
        
        return titles.get(anomaly_type, "Anomalous activity detected")
    
    def _generate_description(self, anomaly_type: str, record: Dict[str, Any]) -> str:
        """Generate a detailed description of the anomaly."""
        descriptions = {
            "unusual_time_access": f"User activity detected during off-hours ({record.get('timestamp', 'Unknown time')}) from {record.get('location', 'Unknown location')}",
            "performance_anomaly": f"Unusually slow response time detected ({record.get('response_time', 0)}ms) for action: {record.get('action', 'Unknown')}",
            "anonymous_access": f"System access from anonymous user at {record.get('timestamp', 'Unknown time')} from {record.get('ip_address', 'Unknown IP')}",
            "privilege_escalation": f"Attempt to access administrative functions detected. Action: {record.get('action', 'Unknown')} from {record.get('location', 'Unknown')}",
            "destructive_action": f"Potentially destructive action detected: {record.get('action', 'Unknown action')} at {record.get('timestamp', 'Unknown time')}",
            "data_exfiltration": f"Large data access or export operation detected: {record.get('action', 'Unknown action')} from {record.get('location', 'Unknown')}",
            "behavioral_anomaly": f"Unusual pattern in user behavior detected. Action: {record.get('action', 'Unknown')} at {record.get('timestamp', 'Unknown time')}"
        }
        
        return descriptions.get(anomaly_type, "Anomalous activity pattern detected in system logs")
    
    def _generate_impact(self, severity: str, anomaly_type: str) -> str:
        """Generate impact assessment for the anomaly."""
        impacts = {
            "critical": "Immediate threat to system security. Potential data breach or system compromise.",
            "high": "Significant security risk. May lead to unauthorized access or data loss.",
            "medium": "Moderate security concern. Requires investigation and monitoring.",
            "low": "Minor security concern. Monitor for patterns and escalation."
        }
        
        return impacts.get(severity, "Security impact assessment required")
    
    def train_model(self, training_data: List[Dict[str, Any]]) -> bool:
        """Train the anomaly detection model with historical data."""
        try:
            if len(training_data) < 100:
                return False
            
            # Prepare training features
            features = self._prepare_features(training_data)
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Train Isolation Forest
            self.isolation_forest.fit(features_scaled)
            
            # Train DBSCAN for clustering
            self.dbscan.fit(features_scaled)
            
            self.is_trained = True
            self.training_data = training_data
            
            return True
            
        except Exception as e:
            print(f"Model training error: {str(e)}")
            return False
    
    def get_model_status(self) -> Dict[str, Any]:
        """Get the current status of the anomaly detection model."""
        return {
            "is_trained": self.is_trained,
            "training_data_size": len(self.training_data),
            "model_type": "Isolation Forest + DBSCAN",
            "contamination_rate": 0.1,
            "feature_count": len(self.feature_names),
            "last_training": datetime.now().isoformat() if self.is_trained else None,
            "supported_anomaly_types": [
                "unusual_time_access",
                "performance_anomaly", 
                "anonymous_access",
                "privilege_escalation",
                "destructive_action",
                "data_exfiltration",
                "behavioral_anomaly"
            ]
        }
