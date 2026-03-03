"""
Train all AI models on synthetic data.
"""
import sys
import os
import pandas as pd

# Add paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'models'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from water.water_model import WaterUsageModel
from crop.crop_model import CropYieldModel
from energy.energy_model import EnergyConsumptionModel
from income.income_model import IncomeLivelihoodModel

def train_water_model():
    """Train water usage model."""
    print("\n=== Training Water Usage Model ===")
    
    # Load data - use absolute path
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'synthetic_water_data.csv')
    
    df = pd.read_csv(data_path)
    print(f"Loaded {len(df)} water records")
    
    # Train model
    model = WaterUsageModel()
    metrics = model.train(df)
    
    print(f"✅ Training complete")
    print(f"   Baseline groundwater: {metrics['baseline_groundwater']:.2f}")
    print(f"   Training samples: {metrics['training_samples']}")
    print(f"   Train score: {metrics['train_score']:.3f}")
    
    # Save model
    model_path = os.path.join(base_dir, 'models', 'trained', 'water_model.pkl')
    model.save(model_path)
    print(f"✅ Model saved to {model_path}")
    
    return model

def train_crop_model():
    """Train crop yield model."""
    print("\n=== Training Crop Yield Model ===")
    
    # Load data
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'synthetic_crop_data.csv')
    
    df = pd.read_csv(data_path)
    print(f"Loaded {len(df)} crop records")
    
    # Train model
    model = CropYieldModel()
    metrics = model.train(df)
    
    print(f"✅ Training complete")
    print(f"   Train score: {metrics['train_score']:.3f}")
    print(f"   Crop types: {', '.join(metrics['crop_types'])}")
    
    # Save model
    model_path = os.path.join(base_dir, 'models', 'trained', 'crop_model.pkl')
    model.save(model_path)
    print(f"✅ Model saved to {model_path}")
    
    return model

def train_energy_model():
    """Train energy consumption model."""
    print("\n=== Training Energy Consumption Model ===")
    
    # Load data
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'synthetic_energy_data.csv')
    
    df = pd.read_csv(data_path)
    print(f"Loaded {len(df)} energy records")
    
    # Train model
    model = EnergyConsumptionModel()
    metrics = model.train(df)
    
    print(f"✅ Training complete")
    print(f"   Train score: {metrics['train_score']:.3f}")
    print(f"   Cost per kWh: ${metrics['cost_per_kwh']:.3f}")
    
    # Save model
    model_path = os.path.join(base_dir, 'models', 'trained', 'energy_model.pkl')
    model.save(model_path)
    print(f"✅ Model saved to {model_path}")
    
    return model

def train_income_model():
    """Train income and livelihood model."""
    print("\n=== Training Income & Livelihood Model ===")
    
    # Load data
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'synthetic_income_data.csv')
    
    df = pd.read_csv(data_path)
    print(f"Loaded {len(df)} income records")
    
    # Train model
    model = IncomeLivelihoodModel()
    metrics = model.train(df)
    
    print(f"✅ Training complete")
    print(f"   Train score: {metrics['train_score']:.3f}")
    print(f"   Baseline income: ${metrics['baseline_income']:.2f}")
    
    # Save model
    model_path = os.path.join(base_dir, 'models', 'trained', 'income_model.pkl')
    model.save(model_path)
    print(f"✅ Model saved to {model_path}")
    
    return model

def main():
    """Train all models."""
    print("=" * 60)
    print("VillageTwin AI - Model Training")
    print("=" * 60)
    
    # Create output directory
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    trained_dir = os.path.join(base_dir, 'models', 'trained')
    os.makedirs(trained_dir, exist_ok=True)
    
    try:
        # Train all models
        water_model = train_water_model()
        crop_model = train_crop_model()
        energy_model = train_energy_model()
        income_model = train_income_model()
        
        print("\n" + "=" * 60)
        print("✅ All models trained successfully!")
        print("=" * 60)
        
        # Test predictions
        print("\n=== Testing Predictions ===")
        
        # Test water model
        water_pred = water_model.predict(forecast_periods=7)
        print(f"Water: Predicted {len(water_pred['predicted_values']['groundwater_level'])} days")
        
        # Test crop model
        crop_pred = crop_model.predict('wheat', 0.8, 300.0)
        print(f"Crop: Predicted yield = {crop_pred['predicted_values']['yield_kg_per_hectare']:.0f} kg/ha")
        
        # Test energy model
        energy_pred = energy_model.predict()
        print(f"Energy: Predicted demand = {energy_pred['predicted_values']['energy_demand_kwh']:.0f} kWh")
        
        # Test income model
        income_pred = income_model.predict({'wheat': 3000}, 500.0)
        print(f"Income: Predicted income = ${income_pred['predicted_values']['income']:.2f}")
        
        print("\n✅ All predictions successful!")
        
    except Exception as e:
        print(f"\n❌ Error during training: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
