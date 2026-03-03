"""
Generate synthetic village data for training AI models.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

np.random.seed(42)

def generate_water_data(days=365):
    """Generate synthetic water usage data."""
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(days)]
    
    data = []
    for i, date in enumerate(dates):
        # Seasonal pattern for rainfall
        day_of_year = date.timetuple().tm_yday
        seasonal_rainfall = 50 + 100 * np.sin(2 * np.pi * day_of_year / 365)
        rainfall = max(0, seasonal_rainfall + np.random.normal(0, 20))
        
        # Groundwater level influenced by rainfall
        base_groundwater = 50
        rainfall_effect = (rainfall - 50) * 0.3
        seasonal_effect = 10 * np.sin(2 * np.pi * day_of_year / 365)
        groundwater_level = base_groundwater + rainfall_effect + seasonal_effect + np.random.normal(0, 5)
        groundwater_level = max(10, min(90, groundwater_level))
        
        # Irrigation volume inversely related to rainfall
        irrigation_volume = max(50, 300 - rainfall * 1.5 + np.random.normal(0, 30))
        
        data.append({
            'timestamp': date.isoformat(),
            'groundwater_level': round(groundwater_level, 2),
            'rainfall': round(rainfall, 2),
            'irrigation_volume': round(irrigation_volume, 2)
        })
    
    return pd.DataFrame(data)

def generate_crop_data(days=365):
    """Generate synthetic crop yield data."""
    start_date = datetime(2023, 1, 1)
    
    crop_types = ['wheat', 'rice', 'corn', 'vegetables']
    data = []
    
    # Generate data for each crop type
    for crop_type in crop_types:
        for month in range(12):
            date = start_date + timedelta(days=month * 30)
            
            # Base yield varies by crop
            base_yields = {'wheat': 3000, 'rice': 4000, 'corn': 5000, 'vegetables': 2000}
            base_yield = base_yields[crop_type]
            
            # Soil quality
            soil_quality = np.random.uniform(0.6, 0.95)
            
            # Water used
            water_used = np.random.uniform(200, 500)
            
            # Yield influenced by soil and water
            yield_value = base_yield * soil_quality * (water_used / 350) + np.random.normal(0, 200)
            yield_value = max(500, yield_value)
            
            data.append({
                'timestamp': date.isoformat(),
                'crop_type': crop_type,
                'yield': round(yield_value, 2),
                'soil_quality': round(soil_quality, 2),
                'water_used': round(water_used, 2)
            })
    
    return pd.DataFrame(data)

def generate_energy_data(days=365):
    """Generate synthetic energy consumption data."""
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(days)]
    
    data = []
    for date in dates:
        # Energy demand varies with irrigation needs
        day_of_year = date.timetuple().tm_yday
        seasonal_demand = 400 + 200 * np.sin(2 * np.pi * (day_of_year - 90) / 365)
        demand_kwh = max(200, seasonal_demand + np.random.normal(0, 50))
        
        # Cost based on demand
        cost_per_kwh = 0.12
        cost = demand_kwh * cost_per_kwh
        
        # Source type
        source_type = np.random.choice(['grid', 'solar', 'hybrid'], p=[0.6, 0.2, 0.2])
        
        data.append({
            'timestamp': date.isoformat(),
            'demand_kwh': round(demand_kwh, 2),
            'cost': round(cost, 2),
            'source_type': source_type
        })
    
    return pd.DataFrame(data)

def generate_income_data(days=365):
    """Generate synthetic income data."""
    start_date = datetime(2023, 1, 1)
    
    data = []
    num_households = 20
    
    for household_id in range(1, num_households + 1):
        for month in range(12):
            date = start_date + timedelta(days=month * 30)
            
            # Base income varies by household
            base_income = np.random.uniform(3000, 8000)
            
            # Seasonal variation
            month_num = date.month
            seasonal_factor = 1.0 + 0.3 * np.sin(2 * np.pi * month_num / 12)
            
            income = base_income * seasonal_factor + np.random.normal(0, 500)
            income = max(2000, income)
            
            # Expenses typically 60-80% of income
            expense_ratio = np.random.uniform(0.6, 0.8)
            expenses = income * expense_ratio + np.random.normal(0, 300)
            
            data.append({
                'timestamp': date.isoformat(),
                'household_id': f'HH{household_id:03d}',
                'income': round(income, 2),
                'expenses': round(expenses, 2)
            })
    
    return pd.DataFrame(data)

def main():
    """Generate and save all synthetic datasets."""
    print("Generating synthetic village data...")
    
    # Generate data
    water_df = generate_water_data(365)
    crop_df = generate_crop_data(365)
    energy_df = generate_energy_data(365)
    income_df = generate_income_data(365)
    
    # Save as CSV
    water_df.to_csv('synthetic_water_data.csv', index=False)
    crop_df.to_csv('synthetic_crop_data.csv', index=False)
    energy_df.to_csv('synthetic_energy_data.csv', index=False)
    income_df.to_csv('synthetic_income_data.csv', index=False)
    
    # Save as JSON
    water_df.to_json('synthetic_water_data.json', orient='records', indent=2)
    crop_df.to_json('synthetic_crop_data.json', orient='records', indent=2)
    energy_df.to_json('synthetic_energy_data.json', orient='records', indent=2)
    income_df.to_json('synthetic_income_data.json', orient='records', indent=2)
    
    print(f"✅ Generated water data: {len(water_df)} records")
    print(f"✅ Generated crop data: {len(crop_df)} records")
    print(f"✅ Generated energy data: {len(energy_df)} records")
    print(f"✅ Generated income data: {len(income_df)} records")
    print("\nData saved to current directory")

if __name__ == '__main__':
    main()
