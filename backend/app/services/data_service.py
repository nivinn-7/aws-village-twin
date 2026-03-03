from sqlalchemy.orm import Session
from app.db.models import WaterData, CropData, EnergyData, IncomeData
from datetime import datetime
import re
from typing import List, Dict, Any

class DataService:
    def __init__(self, db: Session):
        self.db = db
    
    def ingest_data(self, data_type: str, data: List[Dict[str, Any]], village_id: str) -> Dict[str, Any]:
        """
        Ingest and validate village data.
        Rejects data containing PII.
        """
        # Validate for PII
        self._check_for_pii(data)
        
        # Route to appropriate handler
        if data_type == "water":
            return self._ingest_water_data(data, village_id)
        elif data_type == "crop":
            return self._ingest_crop_data(data, village_id)
        elif data_type == "energy":
            return self._ingest_energy_data(data, village_id)
        elif data_type == "income":
            return self._ingest_income_data(data, village_id)
        else:
            raise ValueError(f"Invalid data_type: {data_type}")
    
    def _check_for_pii(self, data: List[Dict[str, Any]]):
        """
        Check for personally identifiable information.
        Raises ValueError if PII is detected.
        """
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
        
        for record in data:
            for key, value in record.items():
                if isinstance(value, str):
                    if re.search(email_pattern, value):
                        raise ValueError(f"PII detected: email address in field '{key}'")
                    if re.search(phone_pattern, value):
                        raise ValueError(f"PII detected: phone number in field '{key}'")
    
    def _ingest_water_data(self, data: List[Dict[str, Any]], village_id: str) -> Dict[str, Any]:
        records = []
        for item in data:
            record = WaterData(
                village_id=village_id,
                timestamp=datetime.fromisoformat(item['timestamp']),
                groundwater_level=float(item['groundwater_level']),
                rainfall=float(item['rainfall']),
                irrigation_volume=float(item['irrigation_volume'])
            )
            records.append(record)
        
        self.db.bulk_save_objects(records)
        self.db.commit()
        return {"count": len(records)}
    
    def _ingest_crop_data(self, data: List[Dict[str, Any]], village_id: str) -> Dict[str, Any]:
        records = []
        for item in data:
            record = CropData(
                village_id=village_id,
                timestamp=datetime.fromisoformat(item['timestamp']),
                crop_type=item['crop_type'],
                yield_value=float(item['yield']),
                soil_quality=float(item['soil_quality']),
                water_used=float(item['water_used'])
            )
            records.append(record)
        
        self.db.bulk_save_objects(records)
        self.db.commit()
        return {"count": len(records)}
    
    def _ingest_energy_data(self, data: List[Dict[str, Any]], village_id: str) -> Dict[str, Any]:
        records = []
        for item in data:
            record = EnergyData(
                village_id=village_id,
                timestamp=datetime.fromisoformat(item['timestamp']),
                demand_kwh=float(item['demand_kwh']),
                cost=float(item['cost']),
                source_type=item['source_type']
            )
            records.append(record)
        
        self.db.bulk_save_objects(records)
        self.db.commit()
        return {"count": len(records)}
    
    def _ingest_income_data(self, data: List[Dict[str, Any]], village_id: str) -> Dict[str, Any]:
        records = []
        for item in data:
            record = IncomeData(
                village_id=village_id,
                timestamp=datetime.fromisoformat(item['timestamp']),
                household_id=item['household_id'],
                income=float(item['income']),
                expenses=float(item['expenses'])
            )
            records.append(record)
        
        self.db.bulk_save_objects(records)
        self.db.commit()
        return {"count": len(records)}
