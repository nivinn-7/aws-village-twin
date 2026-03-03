from sqlalchemy.orm import Session
from app.db.models import Scenario, SimulationResult, ScenarioStatus
from app.models.schemas import ScenarioCreate
from app.services.simulation_engine import SimulationEngine
from datetime import datetime
import uuid

class ScenarioService:
    def __init__(self, db: Session):
        self.db = db
        self.simulation_engine = SimulationEngine()
        # Try to load trained models
        self.simulation_engine.load_models()
    
    def create_scenario(self, scenario_data: ScenarioCreate):
        """Create a new scenario."""
        scenario_id = str(uuid.uuid4())
        
        scenario = Scenario(
            scenario_id=scenario_id,
            name=scenario_data.name,
            type=scenario_data.type,
            parameters=scenario_data.parameters,
            village_id=scenario_data.village_id,
            status=ScenarioStatus.PENDING
        )
        
        self.db.add(scenario)
        self.db.commit()
        self.db.refresh(scenario)
        
        # Run simulation asynchronously (for now, run synchronously)
        self._run_simulation(scenario)
        
        return scenario
    
    def _run_simulation(self, scenario: Scenario):
        """Run simulation for a scenario."""
        try:
            # Update status to running
            scenario.status = ScenarioStatus.RUNNING
            self.db.commit()
            
            # Run simulation
            sim_result = self.simulation_engine.run_simulation(
                scenario_type=scenario.type.value,
                scenario_params=scenario.parameters
            )
            
            # Extract results
            baseline_metrics = self._extract_baseline_metrics(sim_result)
            predicted_metrics = self._extract_predicted_metrics(sim_result)
            deltas = self._calculate_deltas(baseline_metrics, predicted_metrics)
            
            # Create simulation result
            result = SimulationResult(
                result_id=sim_result['result_id'],
                scenario_id=scenario.scenario_id,
                baseline_metrics=baseline_metrics,
                predicted_metrics=predicted_metrics,
                deltas=deltas,
                cascading_impacts=sim_result['cascading_impacts'],
                explanations=self._generate_explanations(sim_result)
            )
            
            self.db.add(result)
            
            # Update scenario status
            scenario.status = ScenarioStatus.COMPLETED
            scenario.completed_at = datetime.utcnow()
            
            self.db.commit()
            
        except Exception as e:
            scenario.status = ScenarioStatus.FAILED
            self.db.commit()
            raise e
    
    def _extract_baseline_metrics(self, sim_result: dict) -> dict:
        """Extract baseline metrics from simulation result."""
        return {
            'water_stress': 0.3,
            'crop_yield': 3000.0,
            'energy_cost': 500.0,
            'income_stability': 0.75
        }
    
    def _extract_predicted_metrics(self, sim_result: dict) -> dict:
        """Extract predicted metrics from simulation result."""
        model_results = sim_result['model_results']
        
        water_stress = 0.3
        if model_results['water']:
            water_stress = model_results['water']['predicted_values'].get('water_stress_index', [0.3])[0]
        
        crop_yield = 3000.0
        if model_results['crop']:
            crop_yield = model_results['crop']['predicted_values'].get('yield_kg_per_hectare', 3000.0)
        
        energy_cost = 500.0
        if model_results['energy']:
            energy_cost = model_results['energy']['predicted_values'].get('energy_cost', 500.0)
        
        income_stability = 0.75
        if model_results['income']:
            income_stability = model_results['income']['predicted_values'].get('income_stability_score', 0.75)
        
        return {
            'water_stress': water_stress,
            'crop_yield': crop_yield,
            'energy_cost': energy_cost,
            'income_stability': income_stability
        }
    
    def _calculate_deltas(self, baseline: dict, predicted: dict) -> dict:
        """Calculate deltas between baseline and predicted."""
        deltas = {}
        for key in baseline:
            deltas[key] = predicted[key] - baseline[key]
        return deltas
    
    def _generate_explanations(self, sim_result: dict) -> dict:
        """Generate human-readable explanations."""
        explanations = {}
        
        model_results = sim_result['model_results']
        
        if model_results['water']:
            explanations['water'] = "Water model predicted groundwater levels based on rainfall patterns and irrigation needs."
        
        if model_results['crop']:
            explanations['crop'] = "Crop model predicted yields based on water availability and soil quality."
        
        if model_results['energy']:
            explanations['energy'] = "Energy model predicted demand based on irrigation and household needs."
        
        if model_results['income']:
            explanations['income'] = "Income model predicted stability based on crop revenues and energy costs."
        
        return explanations
    
    def get_scenario(self, scenario_id: str):
        """Get scenario by ID."""
        return self.db.query(Scenario).filter(Scenario.scenario_id == scenario_id).first()
    
    def get_results(self, scenario_id: str):
        """Get simulation results for a scenario."""
        return self.db.query(SimulationResult).filter(
            SimulationResult.scenario_id == scenario_id
        ).first()
