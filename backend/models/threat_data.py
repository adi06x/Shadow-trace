from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, JSON
from sqlalchemy.sql import func
from database.connection import Base

class ThreatData(Base):
    __tablename__ = "threat_data"
    
    id = Column(Integer, primary_key=True, index=True)
    country = Column(String(100), nullable=False)
    attacks = Column(Integer, nullable=False, default=0)
    deepfakes = Column(Integer, nullable=False, default=0)
    severity = Column(String(20), nullable=False)  # low, medium, high, critical
    coordinates = Column(JSON, nullable=False)  # [longitude, latitude]
    last_attack = Column(DateTime(timezone=True), nullable=True)
    attack_types = Column(JSON, nullable=True)  # {"ddos": 10, "malware": 5, ...}
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<ThreatData(id={self.id}, country='{self.country}', attacks={self.attacks})>"
