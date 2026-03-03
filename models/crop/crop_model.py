"""
Crop Yield Model - Predicts crop yields and failure risks.
Uses Random Forest Regression for yield prediction.
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from typing import Dict, List, Tuple, Any
from datetime import datetime
import pickle
import os

class CropYieldModel:
    """
    Predicts crop yields and calculates crop failure risk.
    
    Features:
    - Random Forest Regression for yield prediction
    - Crop failure risk calculation
    - Confidence intervals
    - Feature importance for explainability
    - Scenario parameter injection
    """
    
    def __init__(self):
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        self.crop_encoder = LabelEncoder()
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_names = []
        self.crop_types = []
        
    def train(self, historical_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Train the crop yield model on historical data.
        
        Args:
            historical_data: DataFrame with columns:
                - crop_type: str
                - soil_quality: float (0-1)
                - water_used: float
                - yield: float (target)
        
        Returns:
            Training metrics dictionary
        """
        df = historical_data.copy()
        
        # Encode crop types
        df['crop_type_encoded'] = self.crop_encoder.fit_transform(df['crop_type'])
        self.crop_types = self.crop_encoder.classes_.tolist()
        
        # Prepare features
        feature_cols = ['crop_type_encoded', 'soil_quality', 'water_used']
        X = df[feature_cols].values
        y = df['yield'].values
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train model
        self.model.fit(X_scaled, y)
        
        self.feature_names = feature_cols
        self.is_trained = True
        
        # Calculate training score
        train_score = self.model.score(X_scaled, y)
        
        return {
            'status': 'success',
            'train_score': train_score,
            'training_samples': len(df),
            'crop_types': self.crop_types
        }
    
    def predict(
        self,
        crop_type: str,
        soil_quality: float,
        water_availability: float,
        scenario_params: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate crop yield predictions.
        
        Args:
            crop_type: Type of crop
            soil_quality: Soil quality (0-1)
            water_availability: Available water for irrigation
            scenario_params: Optional scenario modifications:
                - water_reduction_percent: float
                - soil_degradation: float
        
        Returns:
            Dictionary with predictions, confidence scores, and failure risk
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        # Apply scenario parameters
        if scenario_params:
            water_reduction = scenario_params.get('water_reduction_percent', 0) / 100.0
            water_availability = water_availability * (1 - water_reduction)
            
            soil_degradation = scenario_params.get('soil_degradation', 0)
            soil_quality = max(0.1, soil_quality - soil_degradation)
        
        # Encode crop type
        if crop_type not in self.crop_types:
            crop_type = self.crop_types[0]  # Default to first crop type
        
        crop_encoded = self.crop_encoder.transform([crop_type])[0]
        
        # Prepare features
        X = np.array([[crop_encoded, soil_quality, water_availability]])
        X_scaled = self.scaler.transform(X)
        
        # Predict yield
        predicted_yield = self.model.predict(X_scaled)[0]
        
        # Get predictions from all trees for confidence interval
        tree_predictions = np.array([tree.predict(X_scaled)[0] for tree in self.model.estimators_])
        lower_bound = np.percentile(tree_predictions, 5)
        upper_bound = np.percentile(tree_predictions, 95)
        
        # Calculate confidence score (inverse of prediction variance)
        prediction_std = tree_predictions.std()
        max_std = predicted_yield * 0.3  # Assume max std is 30% of prediction
        confidence = 1.0 - min(prediction_std / max_std, 1.0) if max_std > 0 else 0.8
        
        # Calculate crop failure risk
        failure_risk = self._calculate_failure_risk(
            predicted_yield, soil_quality, water_availability
        )
        
        # Calculate feature importance
        feature_importance = self._calculate_feature_importance()
        
        predicted_values = {
            'yield_kg_per_hectare': float(predicted_yield),
            'crop_failure_risk': float(failure_risk)
        }
        
        confidence_scores = {
            'yield_kg_per_hectare': float(confidence),
            'crop_failure_risk': float(confidence)
        }
        
        confidence_intervals = {
            'yield_kg_per_hectare': (float(lower_bound), float(upper_bound))
        }
        
        return {
            'model_name': 'CropYieldModel',
            'timestamp': datetime.now(),
            'predicted_values': predicted_values,
            'confidence_scores': confidence_scores,
            'confidence_intervals': confidence_intervals,
            'feature_importance': feature_importance
        }
    
    def _calculate_failure_risk(
        self,
        predicted_yield: float,
        soil_quality: float,
        water_availability: float
    ) -> float:
        """
        Calculate crop failure risk (0-1 scale).
        
        Args:
            predicted_yield: Predicted yield value
            soil_quality: Soil quality (0-1)
            water_availability: Available water
        
        Returns:
            Failure risk between 0 and 1
        """
        # Define thresholds
        min_viable_yield = 1000  # Minimum viable yield
        optimal_water = 350  # Optimal water amount
        
        risk_factors = []
        
        # Yield-based risk
        if predicted_yield < min_viable_yield:
            yield_risk = 1.0 - (predicted_yield / min_viable_yield)
            risk_factors.append(yield_risk)
        else:
            risk_factors.append(0.0)
        
        # Soil quality risk
        soil_risk = 1.0 - soil_quality
        risk_factors.append(soil_risk * 0.5)  # Weight 0.5
        
        # Water availability risk
        water_risk = abs(water_availability - optimal_water) / optimal_water
        risk_factors.append(min(water_risk, 1.0) * 0.7)  # Weight 0.7
        
        # Aggregate risk
        total_risk = sum(risk_factors) / len(risk_factors)
        
        return max(0.0, min(1.0, total_risk))
    
    def _calculate_feature_importance(self) -> List[Tuple[str, float]]:
        """
        Calculate feature importance for explainability.
        
        Returns:
            List of (feature_name, importance_score) tuples
        """
        if not self.is_trained:
            return []
        
        importances = self.model.feature_importances_
        
        feature_importance = [
            (name, float(importance))
            for name, importance in zip(self.feature_names, importances)
        ]
        
        # Sort by importance
        feature_importance.sort(key=lambda x: x[1], reverse=True)
        
        # Map encoded names to readable names
        readable_importance = []
        for name, importance in feature_importance:
            if name == 'crop_type_encoded':
                readable_importance.append(('crop_type', importance))
            else:
                readable_importance.append((name, importance))
        
        return readable_importance[:5]  # Return top 5
    
    def save(self, filepath: str):
        """Save trained model to disk."""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        model_data = {
            'model': self.model,
            'crop_encoder': self.crop_encoder,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'crop_types': self.crop_types,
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
        self.crop_encoder = model_data['crop_encoder']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.crop_types = model_data['crop_types']
        self.is_trained = model_data['is_trained']
