"""
Unit tests for DataService.
"""
import pytest
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from app.services.data_service import DataService
from app.db.models import WaterData, CropData, EnergyData, IncomeData

def test_ingest_water_data_success(db_session):
    """Test successful water data ingestion."""
    service = DataService(db_session)
    
    data = [
        {
            'timestamp': '2024-01-01T00:00:00',
            'groundwater_level': 50.0,
            'rainfall': 100.0,
            'irrigation_volume': 200.0
        }
    ]
    
    result = service.ingest_data("water", data, "test_village")
    
    assert result['count'] == 1
    
    # Verify in database
    stored = db_session.query(WaterData).first()
    assert stored is not None
    assert stored.groundwater_level == 50.0
    assert stored.village_id == "test_village"

def test_ingest_crop_data_success(db_session):
    """Test successful crop data ingestion."""
    service = DataService(db_session)
    
    data = [
        {
            'timestamp': '2024-01-01T00:00:00',
            'crop_type': 'wheat',
            'yield': 1500.0,
            'soil_quality': 0.8,
            'water_used': 300.0
        }
    ]
    
    result = service.ingest_data("crop", data, "test_village")
    
    assert result['count'] == 1
    
    stored = db_session.query(CropData).first()
    assert stored is not None
    assert stored.crop_type == 'wheat'
    assert stored.yield_value == 1500.0

def test_ingest_energy_data_success(db_session):
    """Test successful energy data ingestion."""
    service = DataService(db_session)
    
    data = [
        {
            'timestamp': '2024-01-01T00:00:00',
            'demand_kwh': 500.0,
            'cost': 50.0,
            'source_type': 'grid'
        }
    ]
    
    result = service.ingest_data("energy", data, "test_village")
    
    assert result['count'] == 1
    
    stored = db_session.query(EnergyData).first()
    assert stored is not None
    assert stored.demand_kwh == 500.0
    assert stored.source_type == 'grid'

def test_ingest_income_data_success(db_session):
    """Test successful income data ingestion."""
    service = DataService(db_session)
    
    data = [
        {
            'timestamp': '2024-01-01T00:00:00',
            'household_id': 'HH001',
            'income': 5000.0,
            'expenses': 3000.0
        }
    ]
    
    result = service.ingest_data("income", data, "test_village")
    
    assert result['count'] == 1
    
    stored = db_session.query(IncomeData).first()
    assert stored is not None
    assert stored.household_id == 'HH001'
    assert stored.income == 5000.0

def test_pii_detection_email(db_session):
    """Test PII detection for email addresses."""
    service = DataService(db_session)
    
    data = [
        {
            'timestamp': '2024-01-01T00:00:00',
            'groundwater_level': 50.0,
            'rainfall': 100.0,
            'irrigation_volume': 200.0,
            'contact': 'john.doe@example.com'
        }
    ]
    
    with pytest.raises(ValueError, match="PII detected: email"):
        service.ingest_data("water", data, "test_village")

def test_pii_detection_phone(db_session):
    """Test PII detection for phone numbers."""
    service = DataService(db_session)
    
    data = [
        {
            'timestamp': '2024-01-01T00:00:00',
            'groundwater_level': 50.0,
            'rainfall': 100.0,
            'irrigation_volume': 200.0,
            'phone': '555-123-4567'
        }
    ]
    
    with pytest.raises(ValueError, match="PII detected: phone"):
        service.ingest_data("water", data, "test_village")

def test_invalid_data_type(db_session):
    """Test error handling for invalid data type."""
    service = DataService(db_session)
    
    data = [{'timestamp': '2024-01-01T00:00:00'}]
    
    with pytest.raises(ValueError, match="Invalid data_type"):
        service.ingest_data("invalid_type", data, "test_village")

def test_bulk_ingestion(db_session):
    """Test bulk data ingestion."""
    service = DataService(db_session)
    
    data = [
        {
            'timestamp': f'2024-01-{i:02d}T00:00:00',
            'groundwater_level': 50.0 + i,
            'rainfall': 100.0,
            'irrigation_volume': 200.0
        }
        for i in range(1, 11)
    ]
    
    result = service.ingest_data("water", data, "test_village")
    
    assert result['count'] == 10
    
    stored_count = db_session.query(WaterData).count()
    assert stored_count == 10

def test_multi_village_isolation(db_session):
    """Test that data from different villages is isolated."""
    service = DataService(db_session)
    
    data_v1 = [
        {
            'timestamp': '2024-01-01T00:00:00',
            'groundwater_level': 50.0,
            'rainfall': 100.0,
            'irrigation_volume': 200.0
        }
    ]
    
    data_v2 = [
        {
            'timestamp': '2024-01-01T00:00:00',
            'groundwater_level': 60.0,
            'rainfall': 150.0,
            'irrigation_volume': 250.0
        }
    ]
    
    service.ingest_data("water", data_v1, "village1")
    service.ingest_data("water", data_v2, "village2")
    
    v1_data = db_session.query(WaterData).filter(WaterData.village_id == "village1").all()
    v2_data = db_session.query(WaterData).filter(WaterData.village_id == "village2").all()
    
    assert len(v1_data) == 1
    assert len(v2_data) == 1
    assert v1_data[0].groundwater_level == 50.0
    assert v2_data[0].groundwater_level == 60.0
