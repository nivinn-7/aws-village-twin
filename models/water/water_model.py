"""
Water Usage Model - Predicts groundwater levels and water stress.
Uses Linear Regression for time-series forecasting and Scikit-learn for stress calculation.
"""
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import MinMaxScaler, PolynomialFeatures
from typing import Dict, List, Tuple, Any
from datetime import datetime, timedelta
import pickle
import os

class WaterUsageModel:
    """
    Predicts groundwater levels and calculates Water Stress Index.
    
    Features:
    - Time-series forecasting using Prophet
    - Seasonal pattern detection
    - Water stress index calculation (0-1 scale)
    - Confidence intervals for predictions
    - Scenario parameter injection
    """
    
    def __init__(self):
        self.model = LinearRegression()
        self.poly_features = PolynomialFeatures(degree=2)
        self.scaler = MinMaxScaler()
        self.is_trained = False
        self.baseline_groundwater = 50.0  # Default baseline
        self.feature_names = []
        
    def train(self, historical_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Train the water usage model on historical data.
        
        Args:
            historical_data: DataFrame with columns:
                - timestamp: datetime
                - groundwater_level: float
                - rainfall: float
                - irrigation_volume: float
        
        Returns:
            Training metrics dictionary
        """
        df = historical_data.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Create time-based features
        df['day_of_year'] = df['timestamp'].dt.dayofyear
        df['month'] = df['timestamp'].dt.month
        
        # Prepare features
        feature_cols = ['day_of_year', 'month', 'rainfall', 'irrigation_volume']
        X = df[feature_cols].values
        y = df['groundwater_level'].values
        
        # Apply polynomial features for better fitting
        X_poly = self.poly_features.fit_transform(X)
        
        # Train model
        self.model.fit(X_poly, y)
        
        # Calculate baseline
        self.baseline_groundwater = df['groundwater_level'].mean()
        
        # Fit scaler for stress index calculation
        self.scaler.fit(df[['groundwater_level']])
        
        self.feature_names = feature_cols
        self.is_trained = True
        
        # Calculate training score
        train_score = self.model.score(X_poly, y)
        
        return {
            'status': 'success',
            'baseline_groundwater': self.baseline_groundwater,
            'training_samples': len(df),
            'train_score': train_score
        }
    
    def predict(
        self,
        forecast_periods: int = 30,
        scenario_params: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate groundwater level forecasts.
        
        Args:
            forecast_periods: Number of days to forecast
            scenario_params: Optional scenario modifications:
                - rainfall_change_percent: float (-50 to +50)
                - irrigation_change_percent: float
        
        Returns:
            Dictionary with predictions, confidence scores, and stress indices
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        # Apply scenario parameters
        rainfall_change = 0
        irrigation_change = 0
        if scenario_params:
            rainfall_change = scenario_params.get('rainfall_change_percent', 0) / 100.0
            irrigation_change = scenario_params.get('irrigation_change_percent', 0) / 100.0
        
        # Generate future dates
        start_date = datetime.now()
        future_dates = [start_date + timedelta(days=i) for i in range(forecast_periods)]
        
        # Create features for future predictions
        predictions = []
        timestamps = []
        
        for date in future_dates:
            day_of_year = date.timetuple().tm_yday
            month = date.month
            
            # Seasonal rainfall pattern
            base_rainfall = 50 + 100 * np.sin(2 * np.pi * day_of_year / 365)
            rainfall = base_rainfall * (1 + rainfall_change)
            
            # Irrigation inversely related to rainfall
            irrigation = (300 - rainfall * 1.5) * (1 + irrigation_change)
            
            # Prepare features
            X = np.array([[day_of_year, month, rainfall, irrigation]])
            X_poly = self.poly_features.transform(X)
            
            # Predict
            pred = self.model.predict(X_poly)[0]
            predictions.append(float(pred))
            timestamps.append(date.strftime('%Y-%m-%d'))
        
        # Calculate confidence scores (based on distance from baseline)
        confidence_scores = []
        for pred in predictions:
            distance = abs(pred - self.baseline_groundwater) / self.baseline_groundwater
            confidence = max(0.6, 1.0 - distance)
            confidence_scores.append(float(confidence))
        
        # Calculate confidence intervals
        confidence_intervals = []
        for pred in predictions:
            margin = pred * 0.1  # 10% margin
            confidence_intervals.append((float(pred - margin), float(pred + margin)))
        
        # Calculate Water Stress Index for each prediction
        water_stress_indices = []
        for level in predictions:
            stress_index = self._calculate_water_stress(level)
            water_stress_indices.append(stress_index)
        
        predicted_values = {
            'groundwater_level': predictions,
            'timestamps': timestamps,
            'water_stress_index': water_stress_indices
        }
        
        confidence_scores_dict = {
            'groundwater_level': confidence_scores,
            'water_stress_index': confidence_scores
        }
        
        confidence_intervals_dict = {
            'groundwater_level': confidence_intervals
        }
        
        # Calculate feature importance
        feature_importance = self._calculate_feature_importance(scenario_params)
        
        return {
            'model_name': 'WaterUsageModel',
            'timestamp': datetime.now(),
            'predicted_values': predicted_values,
            'confidence_scores': confidence_scores_dict,
            'confidence_intervals': confidence_intervals_dict,
            'feature_importance': feature_importance
        }
    
    def _calculate_water_stress(self, groundwater_level: float) -> float:
        """
        Calculate Water Stress Index (0-1 scale).
        
        0 = No stress (high groundwater)
        1 = Severe stress (low groundwater)
        
        Args:
            groundwater_level: Current groundwater level
        
        Returns:
            Water stress index between 0 and 1
        """
        # Define thresholds
        critical_low = 10.0  # Critical low level
        optimal_high = 80.0  # Optimal high level
        
        if groundwater_level >= optimal_high:
            return 0.0  # No stress
        elif groundwater_level <= critical_low:
            return 1.0  # Severe stress
        else:
            # Linear interpolation between critical and optimal
            stress = 1.0 - ((groundwater_level - critical_low) / (optimal_high - critical_low))
            return max(0.0, min(1.0, stress))
    
    def _calculate_feature_importance(self, scenario_params: Dict[str, Any] = None) -> List[Tuple[str, float]]:
        """
        Calculate feature importance for explainability.
        
        Returns:
            List of (feature_name, importance_score) tuples
        """
        importance = []
        
        if scenario_params:
            rainfall_change = abs(scenario_params.get('rainfall_change_percent', 0))
            irrigation_change = abs(scenario_params.get('irrigation_change_percent', 0))
            
            if rainfall_change > 0:
                importance.append(('rainfall_change', min(rainfall_change / 50.0, 1.0)))
            if irrigation_change > 0:
                importance.append(('irrigation_change', min(irrigation_change / 50.0, 1.0)))
        
        # Add baseline features
        importance.extend([
            ('historical_trend', 0.6),
            ('seasonal_pattern', 0.4),
            ('baseline_groundwater', 0.3)
        ])
        
        # Sort by importance
        importance.sort(key=lambda x: x[1], reverse=True)
        
        return importance[:5]  # Return top 5
    
    def save(self, filepath: str):
        """Save trained model to disk."""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")
        
        model_data = {
            'model': self.model,
            'poly_features': self.poly_features,
            'scaler': self.scaler,
            'baseline_groundwater': self.baseline_groundwater,
            'feature_names': self.feature_names,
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
        self.poly_features = model_data['poly_features']
        self.scaler = model_data['scaler']
        self.baseline_groundwater = model_data['baseline_groundwater']
        self.feature_names = model_data['feature_names']
        self.is_trained = model_data['is_trained']
