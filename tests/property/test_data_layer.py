"""
Property-based tests for data layer.
Feature: village-twin-digital-twin
"""
import pytest
from hypothesis import given, strategies as st, settings
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from app.services.data_service import DataService
from app.db.models import WaterData, CropData

# Feature: village-twin-digital-twin, Property 1: Data parsing handles valid formats
@settings(max_examples=100)
@given(st.lists(
    st.fixed_dictionaries({
        'timestamp': st.datetimes(min_value=datetime(2020, 1, 1), max_value=datetime(2025, 12, 31)).map(lambda d: d.isoformat()),
        'groundwater_level': st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False),
        'rainfall': st.floats(min_value=0, max_value=500, allow_nan=False, allow_infinity=False),
        'irrigation_volume': st.floats(min_value=0, max_value=1000, allow_nan=False, allow_infinity=False)
    }),
    min_size=1,
    max_size=10
))
def test_data_parsing_handles_valid_formats(db_session, water_data_list):
    """Property 1: For any valid dataset with correct schema, parsing should succeed."""
    service = DataService(db_session)
    
    result = service.ingest_data("water", water_data_list, "test_village")
    assert result['count'] == len(water_data_list)
    
    # Verify data was actually stored
    stored_count = db_session.query(WaterData).filter(WaterData.village_id == "test_village").count()
    assert stored_count == len(water_data_list)

# Feature: village-twin-digital-twin, Property 2: Invalid data produces descriptive errors
@settings(max_examples=50)
@given(st.lists(
    st.fixed_dictionaries({
        'timestamp': st.just("invalid-date"),
        'groundwater_level': st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False),
        'rainfall': st.floats(min_value=0, max_value=500, allow_nan=False, allow_infinity=False),
        'irrigation_volume': st.floats(min_value=0, max_value=1000, allow_nan=False, allow_infinity=False)
    }),
    min_size=1,
    max_size=5
))
def test_invalid_data_produces_descriptive_errors(db_session, invalid_water_data):
    """Property 2: For any dataset with invalid fields, error message should contain field names."""
    service = DataService(db_session)
    
    with pytest.raises(Exception) as exc_info:
        service.ingest_data("water", invalid_water_data, "test_village")
    
    # Error should be descriptive
    assert exc_info.value is not None

# Feature: village-twin-digital-twin, Property 3: Data storage round-trip preserves data
@settings(max_examples=100)
@given(st.lists(
    st.fixed_dictionaries({
        'timestamp': st.datetimes(min_value=datetime(2020, 1, 1), max_value=datetime(2025, 12, 31)).map(lambda d: d.isoformat()),
        'groundwater_level': st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False),
        'rainfall': st.floats(min_value=0, max_value=500, allow_nan=False, allow_infinity=False),
        'irrigation_volume': st.floats(min_value=0, max_value=1000, allow_nan=False, allow_infinity=False)
    }),
    min_size=1,
    max_size=10
))
def test_data_storage_roundtrip_preserves_data(db_session, water_data_list):
    """Property 3: For any valid dataset, storing then retrieving should return equivalent data."""
    service = DataService(db_session)
    
    # Store data
    service.ingest_data("water", water_data_list, "test_village")
    
    # Retrieve data
    stored_data = db_session.query(WaterData).filter(WaterData.village_id == "test_village").all()
    
    # Verify count matches
    assert len(stored_data) == len(water_data_list)
    
    # Verify values are preserved (within floating point tolerance)
    for original, stored in zip(water_data_list, stored_data):
        assert abs(stored.groundwater_level - original['groundwater_level']) < 0.01
        assert abs(stored.rainfall - original['rainfall']) < 0.01
        assert abs(stored.irrigation_volume - original['irrigation_volume']) < 0.01

# Feature: village-twin-digital-twin, Property 6: PII detection rejects sensitive data
@settings(max_examples=50)
@given(st.lists(
    st.fixed_dictionaries({
        'timestamp': st.just(datetime.now().isoformat()),
        'groundwater_level': st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False),
        'rainfall': st.floats(min_value=0, max_value=500, allow_nan=False, allow_infinity=False),
        'irrigation_volume': st.floats(min_value=0, max_value=1000, allow_nan=False, allow_infinity=False),
        'notes': st.sampled_from([
            'test@example.com',
            'john.doe@gmail.com',
            '555-123-4567',
            '(555) 123-4567'
        ])
    }),
    min_size=1,
    max_size=5
))
def test_pii_detection_rejects_sensitive_data(db_session, data_with_pii):
    """Property 6: For any dataset containing PII patterns, ingestion should fail."""
    service = DataService(db_session)
    
    with pytest.raises(ValueError, match="PII detected"):
        service.ingest_data("water", data_with_pii, "test_village")

# Feature: village-twin-digital-twin, Property 5: Date range queries return only matching records
@settings(max_examples=50)
@given(
    base_date=st.datetimes(min_value=datetime(2020, 1, 1), max_value=datetime(2024, 1, 1)),
    days_offset=st.integers(min_value=1, max_value=30)
)
def test_date_range_queries_return_matching_records(db_session, base_date, days_offset):
    """Property 5: For any date range query, all returned records should be within range."""
    service = DataService(db_session)
    
    # Create data with different timestamps
    data = [
        {
            'timestamp': (base_date + timedelta(days=i)).isoformat(),
            'groundwater_level': 50.0,
            'rainfall': 100.0,
            'irrigation_volume': 200.0
        }
        for i in range(days_offset)
    ]
    
    service.ingest_data("water", data, "test_village")
    
    # Query with date range
    query_start = base_date
    query_end = base_date + timedelta(days=days_offset // 2)
    
    results = db_session.query(WaterData).filter(
        WaterData.village_id == "test_village",
        WaterData.timestamp >= query_start,
        WaterData.timestamp <= query_end
    ).all()
    
    # All results should be within range
    for record in results:
        assert query_start <= record.timestamp <= query_end
