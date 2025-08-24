import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, mean_absolute_percentage_error, r2_score
from typing import Dict, List, Tuple
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class ModelEvaluator:
    """Model evaluation and backtesting utilities."""
    
    def __init__(self):
        self.evaluation_results = {}
    
    def calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """Calculate comprehensive evaluation metrics."""
        
        metrics = {
            'mae': mean_absolute_error(y_true, y_pred),
            'mse': mean_squared_error(y_true, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_true, y_pred)),
            'mape': mean_absolute_percentage_error(y_true, y_pred),
            'r2': r2_score(y_true, y_pred)
        }
        
        # Additional custom metrics
        metrics['smape'] = self.symmetric_mape(y_true, y_pred)
        metrics['directional_accuracy'] = self.directional_accuracy(y_true, y_pred)
        metrics['max_error'] = np.max(np.abs(y_true - y_pred))
        metrics['median_ae'] = np.median(np.abs(y_true - y_pred))
        
        return metrics
    
    def symmetric_mape(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate Symmetric Mean Absolute Percentage Error."""
        return np.mean(2 * np.abs(y_true - y_pred) / (np.abs(y_true) + np.abs(y_pred))) * 100
    
    def directional_accuracy(self, y_true: np.ndarray, y_pred: np.ndarray) -> float:
        """Calculate directional accuracy (trend prediction accuracy)."""
        if len(y_true) < 2:
            return 0.0
        
        true_direction = np.diff(y_true) > 0
        pred_direction = np.diff(y_pred) > 0
        
        return np.mean(true_direction == pred_direction) * 100
    
    def rolling_window_backtest(self, df: pd.DataFrame, model, target_col: str,
                              window_size: int = 365, step_size: int = 30,
                              min_train_size: int = 100) -> Dict:
        """Perform rolling window backtesting."""
        
        logger.info(f"Starting rolling window backtest with window_size={window_size}, step_size={step_size}")
        
        df = df.sort_values('date').reset_index(drop=True)
        results = []
        
        # Feature columns (exclude target and metadata)
        feature_cols = [col for col in df.columns 
                       if col not in [target_col, 'date', 'commodity_id', 'market_id']]
        
        start_idx = min_train_size
        
        while start_idx + window_size < len(df):
            end_idx = start_idx + window_size
            
            # Training data
            train_data = df.iloc[start_idx:end_idx]
            X_train = train_data[feature_cols].values
            y_train = train_data[target_col].values
            
            # Test data (next step_size points)
            test_end_idx = min(end_idx + step_size, len(df))
            test_data = df.iloc[end_idx:test_end_idx]
            X_test = test_data[feature_cols].values
            y_test = test_data[target_col].values
            
            if len(X_test) == 0:
                break
            
            try:
                # Train model
                model.fit(X_train, y_train)
                
                # Predict
                y_pred = model.predict(X_test)
                
                # Calculate metrics
                metrics = self.calculate_metrics(y_test, y_pred)
                
                # Store results
                result = {
                    'train_start': train_data['date'].iloc[0],
                    'train_end': train_data['date'].iloc[-1],
                    'test_start': test_data['date'].iloc[0],
                    'test_end': test_data['date'].iloc[-1],
                    'train_size': len(X_train),
                    'test_size': len(X_test),
                    **metrics
                }
                
                results.append(result)
                
            except Exception as e:
                logger.warning(f"Error in backtest window {start_idx}-{end_idx}: {str(e)}")
            
            start_idx += step_size
        
        if not results:
            return {'error': 'No successful backtest windows'}
        
        # Aggregate results
        results_df = pd.DataFrame(results)
        
        summary = {
            'total_windows': len(results),
            'avg_metrics': {
                'mae': results_df['mae'].mean(),
                'rmse': results_df['rmse'].mean(),
                'mape': results_df['mape'].mean(),
                'r2': results_df['r2'].mean(),
                'directional_accuracy': results_df['directional_accuracy'].mean()
            },
            'std_metrics': {
                'mae': results_df['mae'].std(),
                'rmse': results_df['rmse'].std(),
                'mape': results_df['mape'].std(),
                'r2': results_df['r2'].std()
            },
            'best_window': results_df.loc[results_df['mape'].idxmin()].to_dict(),
            'worst_window': results_df.loc[results_df['mape'].idxmax()].to_dict(),
            'detailed_results': results
        }
        
        logger.info(f"Backtest complete. Average MAPE: {summary['avg_metrics']['mape']:.4f}")
        
        return summary
    
    def model_stability_analysis(self, results: List[Dict]) -> Dict:
        """Analyze model stability over time."""
        
        if not results:
            return {'error': 'No results provided'}
        
        results_df = pd.DataFrame(results)
        results_df['test_start'] = pd.to_datetime(results_df['test_start'])
        
        # Calculate trend in performance metrics
        time_numeric = pd.to_numeric(results_df['test_start'])
        
        stability_metrics = {
            'mape_trend': np.polyfit(time_numeric, results_df['mape'], 1)[0],
            'rmse_trend': np.polyfit(time_numeric, results_df['rmse'], 1)[0],
            'mape_volatility': results_df['mape'].std(),
            'rmse_volatility': results_df['rmse'].std(),
            'performance_decline': results_df['mape'].iloc[-5:].mean() > results_df['mape'].iloc[:5].mean()
        }
        
        return stability_metrics

    def cross_validation_analysis(self, cv_results: Dict) -> Dict:
        """Analyze cross-validation results."""
        
        analysis = {
            'consistency': {
                'mape_cv': np.std(cv_results['mape_scores']),
                'rmse_cv': np.std(cv_results['rmse_scores']),
                'is_consistent': np.std(cv_results['mape_scores']) < 0.05
            },
            'performance': {
                'avg_mape': np.mean(cv_results['mape_scores']),
                'avg_rmse': np.mean(cv_results['rmse_scores']),
                'best_fold_mape': np.min(cv_results['mape_scores']),
                'worst_fold_mape': np.max(cv_results['mape_scores'])
            }
        }
        
        return analysis