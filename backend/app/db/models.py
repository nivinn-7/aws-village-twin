from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.db.database import Base

class ScenarioType(str, enum.Enum):
    RAINFALL_CHANGE = "RAINFALL_CHANGE"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    CROP_PATTERN = "CROP_PATTERN"
    POLICY = "POLICY"

class ScenarioStatus(str, enum.Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class WaterData(Base):
    __tablename__ = "water_data"
    
    id = Column(Integer, primary_key=True, index=True)
    village_id = Column(String, index=True, default="default")
    timestamp = Column(DateTime, nullable=False, index=True)
    groundwater_level = Column(Float, nullable=False)
    rainfall = Column(Float, nullable=False)
    irrigation_volume = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class CropData(Base):
    __tablename__ = "crop_data"
    
    id = Column(Integer, primary_key=True, index=True)
    village_id = Column(String, index=True, default="default")
    timestamp = Column(DateTime, nullable=False, index=True)
    crop_type = Column(String, nullable=False)
    yield_value = Column(Float, nullable=False)
    soil_quality = Column(Float, nullable=False)
    water_used = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class EnergyData(Base):
    __tablename__ = "energy_data"
    
    id = Column(Integer, primary_key=True, index=True)
    village_id = Column(String, index=True, default="default")
    timestamp = Column(DateTime, nullable=False, index=True)
    demand_kwh = Column(Float, nullable=False)
    cost = Column(Float, nullable=False)
    source_type = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class IncomeData(Base):
    __tablename__ = "income_data"
    
    id = Column(Integer, primary_key=True, index=True)
    village_id = Column(String, index=True, default="default")
    timestamp = Column(DateTime, nullable=False, index=True)
    household_id = Column(String, nullable=False)
    income = Column(Float, nullable=False)
    expenses = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Scenario(Base):
    __tablename__ = "scenarios"
    
    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(String, unique=True, index=True, nullable=False)
    village_id = Column(String, index=True, default="default")
    name = Column(String, nullable=False)
    type = Column(SQLEnum(ScenarioType), nullable=False)
    parameters = Column(JSON, nullable=False)
    status = Column(SQLEnum(ScenarioStatus), default=ScenarioStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    results = relationship("SimulationResult", back_populates="scenario", cascade="all, delete-orphan")

class SimulationResult(Base):
    __tablename__ = "simulation_results"
    
    id = Column(Integer, primary_key=True, index=True)
    result_id = Column(String, unique=True, index=True, nullable=False)
    scenario_id = Column(String, ForeignKey("scenarios.scenario_id"), nullable=False)
    baseline_metrics = Column(JSON, nullable=False)
    predicted_metrics = Column(JSON, nullable=False)
    deltas = Column(JSON, nullable=False)
    cascading_impacts = Column(JSON, nullable=False)
    explanations = Column(JSON, nullable=False)
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    scenario = relationship("Scenario", back_populates="results")
