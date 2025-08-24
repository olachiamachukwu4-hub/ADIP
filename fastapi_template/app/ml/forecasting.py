import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_percentage_error, mean_squared_error
from typing import Dict, List, Tuple, Optional
import joblib
import logging
from datetime import datetime, timedelta
import json

from app.core.config import settings
from app.ml.feature_engineering import FeatureEngineer
from app.ml.model_evaluation import ModelEvaluator

logger = logging.getLogger(__name__)

class PriceForecastModel:
    """Price forecasting model using ensemble methods."""
    
    def __init__(self, commodity_id: str, market_id: str):
        self.commodity_id = commodity_id
        self.market_id = market_id
        self.models = {
            'ridge': Ridge(alpha=1.0),
            'random_forest': RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
        }
        self.scaler = StandardScaler()
        self.feature_engineer = FeatureEngineer()
        self.evaluator = ModelEvaluator()
        self.trained_models = {}
        self.feature_importance = {}
        self.performance_metrics = {}
        
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for model training."""
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').reset_index(drop=True)
        
        # Engineer features
        df = self.feature_engineer.create_lag_features(df, 'price', lags=[1, 2, 3, 7, 14, 30])
        df = self.feature_engineer.create_rolling_features(df, 'price', windows=[7, 14, 30])
        df = self.feature_engineer.create_seasonal_features(df, 'date')
        df = self.feature_engineer.create_volatility_features(df, 'price', window=30)
        
        # Handle missing values
        df = df.fillna(method='forward').fillna(method='backward')
        
        return df
    
    def train(self, df: pd.DataFrame, target_col: str = 'price') -> Dict:
        """Train forecasting models with cross-validation."""
        logger.info(f"Training models for commodity {self.commodity_id}, market {self.market_id}")
        
        # Prepare features
        df_features = self.prepare_features(df)
        
        # Define feature columns (exclude target and date)
        feature_cols = [col for col in df_features.columns 
                       if col not in [target_col, 'date', 'commodity_id', 'market_id']]
        
        X = df_features[feature_cols].values
        y = df_features[target_col].values
        
        # Remove rows with NaN
        mask = ~(np.isnan(X).any(axis=1) | np.isnan(y))
        X = X[mask]
        y = y[mask]
        
        if len(X) < 50:  # Minimum samples required
            raise ValueError(f"Insufficient data: only {len(X)} samples available")
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Time series cross-validation
        tscv = TimeSeriesSplit(n_splits=5)
        
        results = {}
        
        for name, model in self.models.items():
            cv_scores = []
            cv_mape_scores = []
            
            for train_idx, val_idx in tscv.split(X_scaled):
                X_train, X_val = X_scaled[train_idx], X_scaled[val_idx]
                y_train, y_val = y[train_idx], y[val_idx]
                
                # Train model
                model.fit(X_train, y_train)
                
                # Predict
                y_pred = model.predict(X_val)
                
                # Calculate metrics
                mse = mean_squared_error(y_val, y_pred)
                mape = mean_absolute_percentage_error(y_val, y_pred)
                
                cv_scores.append(mse)
                cv_mape_scores.append(mape)
            
            avg_mse = np.mean(cv_scores)
            avg_mape = np.mean(cv_mape_scores)
            
            results[name] = {
                'mse': avg_mse,
                'rmse': np.sqrt(avg_mse),
                'mape': avg_mape,
                'model': model
            }
            
            logger.info(f"{name} - RMSE: {np.sqrt(avg_mse):.4f}, MAPE: {avg_mape:.4f}")
        
        # Select best model based on MAPE
        best_model_name = min(results.keys(), key=lambda k: results[k]['mape'])
        best_model = results[best_model_name]['model']
        
        # Train best model on all data
        best_model.fit(X_scaled, y)
        self.trained_models[best_model_name] = best_model
        self.performance_metrics = results[best_model_name]
        
        # Feature importance
        if hasattr(best_model, 'feature_importances_'):
            importance_dict = dict(zip(feature_cols, best_model.feature_importances_))
            self.feature_importance = dict(sorted(importance_dict.items(), 
                                                key=lambda x: x[1], reverse=True))
        
        logger.info(f"Best model: {best_model_name} with MAPE: {results[best_model_name]['mape']:.4f}")
        
        return {
            'best_model': best_model_name,
            'performance': results[best_model_name],
            'feature_importance': self.feature_importance,
            'training_samples': len(X),
            'feature_count': len(feature_cols)
        }
    
    def predict(self, df: pd.DataFrame, horizons: List[int] = [30, 90, 180]) -> Dict:
        """Generate forecasts for specified horizons."""
        if not self.trained_models:
            raise ValueError("Model not trained. Call train() first.")
        
        # Get the best model
        best_model_name = min(self.performance_metrics.keys(), 
                            key=lambda k: self.performance_metrics[k]['mape'])
        model = self.trained_models[best_model_name]
        
        # Prepare features for the latest data point
        df_features = self.prepare_features(df)
        feature_cols = [col for col in df_features.columns 
                       if col not in ['price', 'date', 'commodity_id', 'market_id']]
        
        # Get latest feature vector
        latest_features = df_features[feature_cols].iloc[-1:].values
        latest_features_scaled = self.scaler.transform(latest_features)
        
        forecasts = {}
        
        for horizon in horizons:
            # Simple approach: use current features to predict future price
            # In practice, you'd implement recursive forecasting
            prediction = model.predict(latest_features_scaled)[0]
            
            # Calculate confidence intervals (simplified)
            mape = self.performance_metrics['mape']
            uncertainty = prediction * (mape / 100)
            
            forecasts[horizon] = {
                'predicted_price': float(prediction),
                'lower_bound': float(prediction - 1.96 * uncertainty),
                'upper_bound': float(prediction + 1.96 * uncertainty),
                'confidence_level': 0.95,
                'model_name': best_model_name,
                'mape': mape
            }
        
        return forecasts
    
    def save_model(self, filepath: str) -> None:
        """Save trained model to file."""
        model_data = {
            'commodity_id': self.commodity_id,
            'market_id': self.market_id,
            'trained_models': self.trained_models,
            'scaler': self.scaler,
            'feature_importance': self.feature_importance,
            'performance_metrics': self.performance_metrics,
            'timestamp': datetime.utcnow().isoformat()
        }
        joblib.dump(model_data, filepath)
        logger.info(f"Model saved to {filepath}")
    
    def load_model(self, filepath: str) -> None:
        """Load trained model from file."""
        model_data = joblib.load(filepath)
        self.commodity_id = model_data['commodity_id']
        self.market_id = model_data['market_id']
        self.trained_models = model_data['trained_models']
        self.scaler = model_data['scaler']
        self.feature_importance = model_data['feature_importance']
        self.performance_metrics = model_data['performance_metrics']
        logger.info(f"Model loaded from {filepath}")


class ForecastingService:
    """Service for managing price forecasting operations."""
    
    def __init__(self):
        self.models = {}  # Cache for trained models
        
    def train_commodity_model(self, df: pd.DataFrame, commodity_id: str, 
                            market_id: str) -> Dict:
        """Train a forecasting model for a specific commodity-market pair."""
        
        model_key = f"{commodity_id}_{market_id}"
        model = PriceForecastModel(commodity_id, market_id)
        
        try:
            results = model.train(df)
            self.models[model_key] = model
            
            return {
                'status': 'success',
                'model_key': model_key,
                'results': results
            }
        except Exception as e:
            logger.error(f"Error training model {model_key}: {str(e)}")
            return {
                'status': 'error',
                'model_key': model_key,
                'error': str(e)
            }
    
    def generate_forecasts(self, df: pd.DataFrame, commodity_id: str, 
                         market_id: str, horizons: List[int] = None) -> Dict:
        """Generate forecasts for a commodity-market pair."""
        
        if horizons is None:
            horizons = settings.FORECAST_HORIZONS
        
        model_key = f"{commodity_id}_{market_id}"
        
        if model_key not in self.models:
            # Train model if not cached
            train_result = self.train_commodity_model(df, commodity_id, market_id)
            if train_result['status'] == 'error':
                return train_result
        
        model = self.models[model_key]
        
        try:
            forecasts = model.predict(df, horizons)
            
            return {
                'status': 'success',
                'commodity_id': commodity_id,
                'market_id': market_id,
                'forecasts': forecasts,
                'generated_at': datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error generating forecasts for {model_key}: {str(e)}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def batch_forecast(self, data_dict: Dict[str, pd.DataFrame]) -> Dict:
        """Generate forecasts for multiple commodity-market pairs."""
        
        results = {}
        
        for key, df in data_dict.items():
            commodity_id, market_id = key.split('_', 1)
            result = self.generate_forecasts(df, commodity_id, market_id)
            results[key] = result
        
        return {
            'batch_results': results,
            'total_processed': len(data_dict),
            'successful': len([r for r in results.values() if r['status'] == 'success']),
            'failed': len([r for r in results.values() if r['status'] == 'error'])
        }