"""
Income and Livelihood Model - Predicts income stability and resilience.
Uses simplified regression for probabilistic forecasting.
"""
import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Tuple, Any
from datetime import datetime
import pickle
import os

class IncomeLivelihoodModel:
    """
    Predicts income stability and calculates resilience index.
    
    Features:
    - Ridge Regression for income prediction
    - Income stability score calculation (0-1)
    - Resilience index calculation (0-1)
    - Integration with crop yields and energy costs
    """
    
    def __init__(self):
        self.model = Ridge(alpha=1.0)
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = []
        self.baseline_income = 5000.0
        
    def train(self, historical_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Train the income model.
        
        Args:
            historical_data: DataFrame with columns:
                - income: float (target)
                - expenses: float
                - crop_revenue: float (optional)
                - energy_cost: float (optional)
        
        Returns:
            Training metrics dictionary
        """
        df = historical_data.copy()
        
        # Feature engineering
        features = []
        feature_names = []
        
        if 'expenses' in df.columns:
            features.append(df['expenses'].values)
            feature_names.append('expenses')
        
        if 'crop_revenue' in df.columns:
            features.append(df['crop_revenue'].values)
            feature_names.append('crop_revenue')
        
        if 'energy_cost' in df.columns:
            features.append(df['energy_cost'].values)
            feature_names.append('energy_cost')
        
        # If no features, estimate from income
        if len(features) == 0:
            features.append(df['income'].values * 0.7)  # Expenses
            feature_names = ['expenses']
        
        X = np.column_stack(features)
        y = df['income'].values
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled, y)
        
        self.feature_names = feature_names
        self.baseline_income = y.mean()
        self.is_trained = True
        
        # Calculate training score
        train_score = self.model.score(X_scaled, y)
        
        return {
            'status': 'success',
            'train_score': train_score,
            'training_samples': len(df),
            'baseline_income': self.baseline_income
        }
    
    def predict(
        self,
        crop_yields: Dict[str, float],
        energy_costs: float,
        market_prices: Dict[str, float] = None,
        scenario_params: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate income predictions.
        
        Args:
            crop_yields: Dictionary of crop yields by type
            energy_costs: Total energy costs
            market_prices: Market prices for crops
            scenario_params: Optional scenario modifications:
                - subsidy_amount: float
                - market_price_change: float (percentage)
        
        Returns:
            Dictionary with predictions and confidence scores
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        # Default market prices
        if market_prices is None:
            market_prices = {
                'wheat': 0.5,
                'rice': 0.6,
                'corn': 0.4,
                'vegetables': 0.8
            }
        
        # Apply scenario parameters
        subsidy = 0.0
        price_multiplier = 1.0
        
        if scenario_params:
            subsidy = scenario_params.get('subsidy_amount', 0.0)
            price_change = scenario_params.get('market_price_change', 0.0)
            price_multiplier = 1.0 + (price_change / 100.0)
        
        # Calculate crop revenue
        crop_revenue = 0.0
        for crop_type, yield_value in crop_yields.items():
            price = market_prices.get(crop_type, 0.5) * price_multiplier
            crop_revenue += yield_value * price
        
        # Estimate expenses (crop revenue - energy costs + baseline)
        expenses = max(1000, crop_revenue * 0.6 + energy_costs)
        
        # Prepare features
        features = []
        if 'expenses' in self.feature_names:
            features.append(expenses)
        if 'crop_revenue' in self.feature_names:
            features.append(crop_revenue)
        if 'energy_cost' in self.feature_names:
            features.append(energy_costs)
        
        X = np.array([features])
        X_scaled = self.scaler.transform(X)
        
        # Predict income
        predicted_income = self.model.predict(X_scaled)[0]
        
        # Add subsidy
        predicted_income += subsidy
        
        # Calculate income stability score
        stability_score = self._calculate_stability_score(
            predicted_income, expenses, crop_revenue
        )
        
        # Calculate resilience index
        resilience_index = self._calculate_resilience_index(
            predicted_income, expenses, stability_score
        )
        
        # Calculate confidence
        income_variance = abs(predicted_income - self.baseline_income) / self.baseline_income
        confidence = max(0.6, 1.0 - income_variance)
        
        # Calculate feature importance
        feature_importance = self._calculate_feature_importance()
        
        predicted_values = {
            'income': float(predicted_income),
            'income_stability_score': float(stability_score),
            'resilience_index': float(resilience_index),
            'net_income': float(predicted_income - expenses)
        }
        
        confidence_scores = {
            'income': float(confidence),
            'income_stability_score': float(confidence),
            'resilience_index': float(confidence)
        }
        
        confidence_intervals = {
            'income': (
                float(predicted_income * 0.85),
                float(predicted_income * 1.15)
            )
        }
        
        return {
            'model_name': 'IncomeLivelihoodModel',
            'timestamp': datetime.now(),
            'predicted_values': predicted_values,
            'confidence_scores': confidence_scores,
            'confidence_intervals': confidence_intervals,
            'feature_importance': feature_importance
        }
    
    def _calculate_stability_score(
        self,
        income: float,
        expenses: float,
        crop_revenue: float
    ) -> float:
        """
        Calculate income stability score (0-1).
        
        Higher score = more stable income
        
        Args:
            income: Predicted income
            expenses: Total expenses
            crop_revenue: Revenue from crops
        
        Returns:
            Stability score between 0 and 1
        """
        # Income-to-expense ratio
        if expenses > 0:
            income_ratio = income / expenses
        else:
            income_ratio = 1.0
        
        # Optimal ratio is around 1.5 (50% savings)
        if income_ratio >= 1.5:
            ratio_score = 1.0
        elif income_ratio >= 1.0:
            ratio_score = (income_ratio - 1.0) / 0.5
        else:
            ratio_score = income_ratio * 0.5  # Penalty for deficit
        
        # Diversification score (simplified)
        diversification_score = 0.7  # Assume moderate diversification
        
        # Combine scores
        stability = (ratio_score * 0.7 + diversification_score * 0.3)
        
        return max(0.0, min(1.0, stability))
    
    def _calculate_resilience_index(
        self,
        income: float,
        expenses: float,
        stability_score: float
    ) -> float:
        """
        Calculate resilience index (0-1).
        
        Measures ability to withstand shocks.
        
        Args:
            income: Predicted income
            expenses: Total expenses
            stability_score: Income stability score
        
        Returns:
            Resilience index between 0 and 1
        """
        # Savings capacity
        net_income = income - expenses
        savings_ratio = net_income / income if income > 0 else 0
        savings_score = max(0, min(1.0, savings_ratio * 2))  # 50% savings = 1.0
        
        # Combine with stability
        resilience = (stability_score * 0.6 + savings_score * 0.4)
        
        return max(0.0, min(1.0, resilience))
    
    def _calculate_feature_importance(self) -> List[Tuple[str, float]]:
        """
        Calculate feature importance for explainability.
        
        Returns:
            List of (feature_name, importance_score) tuples
        """
        if not self.is_trained:
            return []
        
        # For Ridge regression, use absolute coefficients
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
        
        return feature_importance[:5]
    
    def save(self, filepath: str):
        """Save trained model to disk."""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'baseline_income': self.baseline_income,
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
        self.baseline_income = model_data['baseline_income']
        self.is_trained = model_data['is_trained']
