from pydantic import BaseModel, Field, field_validator
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime
from enum import Enum

class ScenarioType(str, Enum):
    RAINFALL_CHANGE = "RAINFALL_CHANGE"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    CROP_PATTERN = "CROP_PATTERN"
    POLICY = "POLICY"

class ScenarioStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class ScenarioCreate(BaseModel):
    name: str
    type: ScenarioType
    parameters: Dict[str, Any]
    village_id: str = "default"

class ScenarioResponse(BaseModel):
    scenario_id: str
    name: str
    type: ScenarioType
    parameters: Dict[str, Any]
    status: ScenarioStatus
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class Prediction(BaseModel):
    model_name: str
    timestamp: datetime
    predicted_values: Dict[str, float]
    confidence_scores: Dict[str, float]
    confidence_intervals: Dict[str, Tuple[float, float]]
    feature_importance: List[Tuple[str, float]]

class CascadingImpact(BaseModel):
    source_system: str
    target_system: str
    impact_magnitude: float
    description: str

class SimulationResultResponse(BaseModel):
    result_id: str
    scenario_id: str
    baseline_metrics: Dict[str, float]
    predicted_metrics: Dict[str, float]
    deltas: Dict[str, float]
    cascading_impacts: List[CascadingImpact]
    explanations: Dict[str, str]
    generated_at: datetime

    class Config:
        from_attributes = True

class VillageStatus(BaseModel):
    timestamp: datetime
    water_status: Dict[str, float]
    crop_status: Dict[str, float]
    energy_status: Dict[str, float]
    income_status: Dict[str, float]
    overall_health_score: float

class DataIngestRequest(BaseModel):
    data_type: str = Field(..., description="Type: water, crop, energy, or income")
    data: List[Dict[str, Any]]
    village_id: str = "default"

    @field_validator('data_type')
    @classmethod
    def validate_data_type(cls, v):
        valid_types = ['water', 'crop', 'energy', 'income']
        if v not in valid_types:
            raise ValueError(f'data_type must be one of {valid_types}')
        return v
