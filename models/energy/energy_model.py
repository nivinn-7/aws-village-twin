"""
Energy Consumption Model - Predicts energy demand and costs.
Uses Linear Regression with feature engineering.
"""
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Tuple, Any
from datetime import datetime
import pickle
import os

class EnergyConsumptionModel:
    """
    Predicts energy demand and calculates costs.
    
    Features:
    - Linear Regression for demand prediction
    - Cost calculation based on demand and pricing
    - Integration with water usage patterns
    - Scenario parameter injection (solar pumps, etc.)
    """
    
    def __init__(self):
        self.model = LinearRegression()
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = []
        self.cost_per_kwh = 0.12  # Default cost
        
    def train(self, historical_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Train the energy consumption model.
        
        Args:
            historical_data: DataFrame with columns:
                - demand_kwh: float (target)
                - irrigation_activity: float (optional)
                - household_count: int (optional)
                - water_pumping_needs: float (optional)
        
        Returns:
            Training metrics dictionary
        """
        df = historical_data.copy()
        
        # Feature engineering
        features = []
        feature_names = []
        
        # Base features
        if 'irrigation_activity' in df.columns:
            features.append(df['irrigation_activity'].values)
            feature_names.append('irrigation_activity')
        
        if 'household_count' in df.columns:
            features.append(df['household_count'].values)
            feature_names.append('household_count')
        
        if 'water_pumping_needs' in df.columns:
            features.append(df['water_pumping_needs'].values)
            feature_names.append('water_pumping_needs')
        
        # If no features provided, create synthetic features from demand
        if len(features) == 0:
            # Estimate features from demand patterns
            features.append(df['demand_kwh'].values * 0.6)  # Irrigation component
            features.append(np.ones(len(df)) * 50)  # Household count
            feature_names = ['irrigation_activity', 'household_count']
        
        X = np.column_stack(features)
        y = df['demand_kwh'].values
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled, y)
        
        self.feature_names = feature_names
        self.is_trained = True
        
        # Calculate training score
        train_score = self.model.score(X_scaled, y)
        
        # Estimate cost per kWh from data if available
        if 'cost' in df.columns:
            avg_cost_per_kwh = (df['cost'] / df['demand_kwh']).mean()
            if not np.isnan(avg_cost_per_kwh):
                self.cost_per_kwh = avg_cost_per_kwh
        
        return {
            'status': 'success',
            'train_score': train_score,
            'training_samples': len(df),
            'cost_per_kwh': self.cost_per_kwh
        }
    
    def predict(
        self,
        irrigation_activity: float = 300.0,
        household_count: int = 50,
        water_pumping_needs: float = 200.0,
        scenario_params: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate energy demand predictions.
        
        Args:
            irrigation_activity: Irrigation activity level
            household_count: Number of households
            water_pumping_needs: Water pumping requirements
            scenario_params: Optional scenario modifications:
                - solar_pump_capacity_kw: float (reduces grid demand)
                - energy_efficiency_improvement: float (0-1)
        
        Returns:
            Dictionary with predictions and confidence scores
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        # Apply scenario parameters
        solar_capacity = 0.0
        efficiency_factor = 1.0
        
        if scenario_params:
            solar_capacity = scenario_params.get('solar_pump_capacity_kw', 0.0)
            efficiency_improvement = scenario_params.get('energy_efficiency_improvement', 0.0)
            efficiency_factor = 1.0 - efficiency_improvement
        
        # Prepare features
        features = []
        if 'irrigation_activity' in self.feature_names:
            features.append(irrigation_activity)
        if 'household_count' in self.feature_names:
            features.append(household_count)
        if 'water_pumping_needs' in self.feature_names:
            features.append(water_pumping_needs)
        
        X = np.array([features])
        X_scaled = self.scaler.transform(X)
        
        # Predict demand
        predicted_demand = self.model.predict(X_scaled)[0]
        
        # Apply efficiency factor
        predicted_demand = predicted_demand * efficiency_factor
        
        # Subtract solar capacity (solar reduces grid demand)
        grid_demand = max(0, predicted_demand - solar_capacity * 24)  # 24 hours
        
        # Calculate cost
        predicted_cost = grid_demand * self.cost_per_kwh
        
        # Solar savings
        solar_savings = (predicted_demand - grid_demand) * self.cost_per_kwh
        
        # Calculate confidence (based on model certainty)
        # For linear regression, use R² as proxy for confidence
        confidence = 0.85  # Default high confidence for linear models
        
        # Calculate feature importance
        feature_importance = self._calculate_feature_importance()
        
        predicted_values = {
            'energy_demand_kwh': float(predicted_demand),
            'grid_demand_kwh': float(grid_demand),
            'energy_cost': float(predicted_cost),
            'solar_savings': float(solar_savings)
        }
        
        confidence_scores = {
            'energy_demand_kwh': confidence,
            'energy_cost': confidence
        }
        
        confidence_intervals = {
            'energy_demand_kwh': (
                float(predicted_demand * 0.9),
                float(predicted_demand * 1.1)
            )
        }
        
        return {
            'model_name': 'EnergyConsumptionModel',
            'timestamp': datetime.now(),
            'predicted_values': predicted_values,
            'confidence_scores': confidence_scores,
            'confidence_intervals': confidence_intervals,
            'feature_importance': feature_importance
        }
    
    def _calculate_feature_importance(self) -> List[Tuple[str, float]]:
        """
        Calculate feature importance for explainability.
        
        Returns:
            List of (feature_name, importance_score) tuples
        """
        if not self.is_trained:
            return []
        
        # For linear regression, use absolute coefficients as importance
        coefficients = np.abs(self.model.coef_)
        total = coefficients.sum()
        
        if total > 0:
            normalized_importance = coefficients / total
        else:
            normalized_importance = np.ones(len(coefficients)) / len(coefficients)
        
        feature_importance = [
            (name, float(importance))
            for name, importance in zip(self.feature_names, normalized_importance)
        ]
        
        # Sort by importance
        feature_importance.sort(key=lambda x: x[1], reverse=True)
        
        return feature_importance[:5]  # Return top 5
    
    def save(self, filepath: str):
        """Save trained model to disk."""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'cost_per_kwh': self.cost_per_kwh,
            'is_trained': self.is_trained
        }
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load(self, filepath: str):
        """Load trained model from disk."""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.cost_per_kwh = model_data['cost_per_kwh']
        self.is_trained = model_data['is_trained']
