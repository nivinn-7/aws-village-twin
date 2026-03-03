"""
Simulation Engine - Orchestrates AI models and computes cascading impacts.
"""
import sys
import os
from typing import Dict, List, Any
from datetime import datetime
import uuid

# Add models to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'models'))

from water.water_model import WaterUsageModel
from crop.crop_model import CropYieldModel
from energy.energy_model import EnergyConsumptionModel
from income.income_model import IncomeLivelihoodModel

class SimulationEngine:
    """
    Orchestrates AI models to simulate village scenarios.
    
    Features:
    - Model orchestration in dependency order
    - Cascading impact tracking
    - Before-and-after comparison
    - Result aggregation
    """
    
    def __init__(self):
        self.water_model = WaterUsageModel()
        self.crop_model = CropYieldModel()
        self.energy_model = EnergyConsumptionModel()
        self.income_model = IncomeLivelihoodModel()
        
    def load_models(self, model_dir: str = 'models/trained'):
        """Load pre-trained models from disk."""
        try:
            self.water_model.load(f'{model_dir}/water_model.pkl')
            self.crop_model.load(f'{model_dir}/crop_model.pkl')
            self.energy_model.load(f'{model_dir}/energy_model.pkl')
            self.income_model.load(f'{model_dir}/income_model.pkl')
            return True
        except Exception as e:
            print(f"Warning: Could not load models: {e}")
            return False
    
    def run_simulation(
        self,
        scenario_type: str,
        scenario_params: Dict[str, Any],
        baseline_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Run complete simulation with all models.
        
        Args:
            scenario_type: Type of scenario (RAINFALL_CHANGE, INFRASTRUCTURE, etc.)
            scenario_params: Scenario-specific parameters
            baseline_data: Optional baseline data for comparison
        
        Returns:
            Complete simulation results with cascading impacts
        """
        result_id = str(uuid.uuid4())
        cascading_impacts = []
        
        # Step 1: Run Water Model
        water_result = self._run_water_model(scenario_type, scenario_params)
        
        # Step 2: Run Crop Model (depends on water)
        crop_result = self._run_crop_model(
            scenario_type,
            scenario_params,
            water_result
        )
        
        # Track cascading impact: Water → Crops
        if water_result and crop_result:
            water_stress = water_result['predicted_values'].get('water_stress_index', [0.5])[0]
            crop_failure_risk = crop_result['predicted_values'].get('crop_failure_risk', 0.5)
            
            if water_stress > 0.5:
                impact_magnitude = water_stress * crop_failure_risk
                cascading_impacts.append({
                    'source_system': 'water',
                    'target_system': 'crops',
                    'impact_magnitude': impact_magnitude,
                    'description': f'Water stress of {water_stress:.2f} increased crop failure risk to {crop_failure_risk:.2f}'
                })
        
        # Step 3: Run Energy Model (depends on water and crops)
        energy_result = self._run_energy_model(
            scenario_type,
            scenario_params,
            water_result,
            crop_result
        )
        
        # Track cascading impact: Water → Energy
        if water_result and energy_result:
            cascading_impacts.append({
                'source_system': 'water',
                'target_system': 'energy',
                'impact_magnitude': 0.3,
                'description': 'Water pumping needs affected energy demand'
            })
        
        # Step 4: Run Income Model (depends on crops and energy)
        income_result = self._run_income_model(
            scenario_type,
            scenario_params,
            crop_result,
            energy_result
        )
        
        # Track cascading impact: Crops + Energy → Income
        if crop_result and energy_result and income_result:
            crop_yield = crop_result['predicted_values'].get('yield_kg_per_hectare', 3000)
            energy_cost = energy_result['predicted_values'].get('energy_cost', 500)
            income_stability = income_result['predicted_values'].get('income_stability_score', 0.7)
            
            impact_magnitude = (1 - income_stability) * 0.5
            cascading_impacts.append({
                'source_system': 'crops_and_energy',
                'target_system': 'income',
                'impact_magnitude': impact_magnitude,
                'description': f'Crop yields and energy costs resulted in income stability of {income_stability:.2f}'
            })
        
        # Aggregate results
        simulation_result = {
            'result_id': result_id,
            'scenario_type': scenario_type,
            'scenario_params': scenario_params,
            'timestamp': datetime.now().isoformat(),
            'model_results': {
                'water': water_result,
                'crop': crop_result,
                'energy': energy_result,
                'income': income_result
            },
            'cascading_impacts': cascading_impacts,
            'overall_health_score': self._calculate_overall_health(
                water_result, crop_result, energy_result, income_result
            )
        }
        
        return simulation_result
    
    def _run_water_model(self, scenario_type: str, scenario_params: Dict[str, Any]) -> Dict[str, Any]:
        """Run water usage model."""
        try:
            if not self.water_model.is_trained:
                return self._generate_mock_water_result()
            
            # Extract water-specific parameters
            water_params = {}
            if scenario_type == 'RAINFALL_CHANGE':
                water_params['rainfall_change_percent'] = scenario_params.get('rainfall_change_percent', 0)
            
            result = self.water_model.predict(
                forecast_periods=30,
                scenario_params=water_params
            )
            return result
        except Exception as e:
            print(f"Water model error: {e}")
            return self._generate_mock_water_result()
    
    def _run_crop_model(
        self,
        scenario_type: str,
        scenario_params: Dict[str, Any],
        water_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run crop yield model."""
        try:
            if not self.crop_model.is_trained:
                return self._generate_mock_crop_result()
            
            # Extract water availability from water model
            water_stress = water_result['predicted_values'].get('water_stress_index', [0.3])[0]
            water_availability = 350 * (1 - water_stress)  # Convert stress to availability
            
            # Extract crop-specific parameters
            crop_params = {}
            if scenario_type == 'CROP_PATTERN':
                crop_params['water_reduction_percent'] = scenario_params.get('water_reduction_percent', 0)
            
            result = self.crop_model.predict(
                crop_type='wheat',
                soil_quality=0.8,
                water_availability=water_availability,
                scenario_params=crop_params
            )
            return result
        except Exception as e:
            print(f"Crop model error: {e}")
            return self._generate_mock_crop_result()
    
    def _run_energy_model(
        self,
        scenario_type: str,
        scenario_params: Dict[str, Any],
        water_result: Dict[str, Any],
        crop_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run energy consumption model."""
        try:
            if not self.energy_model.is_trained:
                return self._generate_mock_energy_result()
            
            # Extract parameters
            energy_params = {}
            if scenario_type == 'INFRASTRUCTURE':
                energy_params['solar_pump_capacity_kw'] = scenario_params.get('solar_pump_capacity_kw', 0)
            
            result = self.energy_model.predict(
                irrigation_activity=300.0,
                household_count=50,
                water_pumping_needs=200.0,
                scenario_params=energy_params
            )
            return result
        except Exception as e:
            print(f"Energy model error: {e}")
            return self._generate_mock_energy_result()
    
    def _run_income_model(
        self,
        scenario_type: str,
        scenario_params: Dict[str, Any],
        crop_result: Dict[str, Any],
        energy_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run income and livelihood model."""
        try:
            if not self.income_model.is_trained:
                return self._generate_mock_income_result()
            
            # Extract crop yields
            crop_yields = {
                'wheat': crop_result['predicted_values'].get('yield_kg_per_hectare', 3000)
            }
            
            # Extract energy costs
            energy_costs = energy_result['predicted_values'].get('energy_cost', 500)
            
            # Extract income-specific parameters
            income_params = {}
            if scenario_type == 'POLICY':
                income_params['subsidy_amount'] = scenario_params.get('subsidy_amount', 0)
            
            result = self.income_model.predict(
                crop_yields=crop_yields,
                energy_costs=energy_costs,
                scenario_params=income_params
            )
            return result
        except Exception as e:
            print(f"Income model error: {e}")
            return self._generate_mock_income_result()
    
    def _calculate_overall_health(
        self,
        water_result: Dict[str, Any],
        crop_result: Dict[str, Any],
        energy_result: Dict[str, Any],
        income_result: Dict[str, Any]
    ) -> float:
        """Calculate overall village health score (0-1)."""
        scores = []
        
        if water_result:
            water_stress = water_result['predicted_values'].get('water_stress_index', [0.5])[0]
            scores.append(1 - water_stress)
        
        if crop_result:
            crop_risk = crop_result['predicted_values'].get('crop_failure_risk', 0.5)
            scores.append(1 - crop_risk)
        
        if income_result:
            income_stability = income_result['predicted_values'].get('income_stability_score', 0.7)
            scores.append(income_stability)
        
        return sum(scores) / len(scores) if scores else 0.5
    
    # Mock result generators for when models aren't trained
    def _generate_mock_water_result(self) -> Dict[str, Any]:
        return {
            'model_name': 'WaterUsageModel',
            'predicted_values': {
                'groundwater_level': [50.0] * 30,
                'water_stress_index': [0.3] * 30
            },
            'confidence_scores': {'groundwater_level': [0.8] * 30}
        }
    
    def _generate_mock_crop_result(self) -> Dict[str, Any]:
        return {
            'model_name': 'CropYieldModel',
            'predicted_values': {
                'yield_kg_per_hectare': 3000.0,
                'crop_failure_risk': 0.2
            },
            'confidence_scores': {'yield_kg_per_hectare': 0.85}
        }
    
    def _generate_mock_energy_result(self) -> Dict[str, Any]:
        return {
            'model_name': 'EnergyConsumptionModel',
            'predicted_values': {
                'energy_demand_kwh': 500.0,
                'energy_cost': 60.0
            },
            'confidence_scores': {'energy_demand_kwh': 0.85}
        }
    
    def _generate_mock_income_result(self) -> Dict[str, Any]:
        return {
            'model_name': 'IncomeLivelihoodModel',
            'predicted_values': {
                'income': 5000.0,
                'income_stability_score': 0.75,
                'resilience_index': 0.70
            },
            'confidence_scores': {'income': 0.80}
        }
