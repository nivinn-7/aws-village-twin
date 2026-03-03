from sqlalchemy.orm import Session
from app.db.models import WaterData, CropData, EnergyData, IncomeData
from app.models.schemas import VillageStatus
from datetime import datetime

class VillageService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_current_status(self, village_id: str) -> VillageStatus:
        """Get current village status across all systems."""
        
        # Get latest data from each system
        latest_water = self.db.query(WaterData).filter(
            WaterData.village_id == village_id
        ).order_by(WaterData.timestamp.desc()).first()
        
        latest_crop = self.db.query(CropData).filter(
            CropData.village_id == village_id
        ).order_by(CropData.timestamp.desc()).first()
        
        latest_energy = self.db.query(EnergyData).filter(
            EnergyData.village_id == village_id
        ).order_by(EnergyData.timestamp.desc()).first()
        
        latest_income = self.db.query(IncomeData).filter(
            IncomeData.village_id == village_id
        ).order_by(IncomeData.timestamp.desc()).first()
        
        # Build status response
        water_status = {}
        if latest_water:
            water_status = {
                "groundwater_level": latest_water.groundwater_level,
                "rainfall": latest_water.rainfall,
                "irrigation_volume": latest_water.irrigation_volume
            }
        
        crop_status = {}
        if latest_crop:
            crop_status = {
                "yield": latest_crop.yield_value,
                "soil_quality": latest_crop.soil_quality
            }
        
        energy_status = {}
        if latest_energy:
            energy_status = {
                "demand_kwh": latest_energy.demand_kwh,
                "cost": latest_energy.cost
            }
        
        income_status = {}
        if latest_income:
            income_status = {
                "income": latest_income.income,
                "expenses": latest_income.expenses
            }
        
        # Calculate overall health score (placeholder)
        overall_health_score = 0.75
        
        return VillageStatus(
            timestamp=datetime.utcnow(),
            water_status=water_status,
            crop_status=crop_status,
            energy_status=energy_status,
            income_status=income_status,
            overall_health_score=overall_health_score
        )
