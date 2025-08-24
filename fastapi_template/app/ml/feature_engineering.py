import pandas as pd
import numpy as np
from typing import List, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class FeatureEngineer:
    """Feature engineering for price forecasting and analysis."""
    
    def create_lag_features(self, df: pd.DataFrame, target_col: str, lags: List[int]) -> pd.DataFrame:
        """Create lagged features for time series."""
        df = df.copy()
        
        for lag in lags:
            df[f'{target_col}_lag_{lag}'] = df[target_col].shift(lag)
        
        return df
    
    def create_rolling_features(self, df: pd.DataFrame, target_col: str, windows: List[int]) -> pd.DataFrame:
        """Create rolling statistical features."""
        df = df.copy()
        
        for window in windows:
            df[f'{target_col}_ma_{window}'] = df[target_col].rolling(window=window).mean()
            df[f'{target_col}_std_{window}'] = df[target_col].rolling(window=window).std()
            df[f'{target_col}_min_{window}'] = df[target_col].rolling(window=window).min()
            df[f'{target_col}_max_{window}'] = df[target_col].rolling(window=window).max()
            
            # Price relative to moving average
            df[f'{target_col}_rel_ma_{window}'] = df[target_col] / df[f'{target_col}_ma_{window}']
        
        return df
    
    def create_seasonal_features(self, df: pd.DataFrame, date_col: str) -> pd.DataFrame:
        """Create seasonal and temporal features."""
        df = df.copy()
        df[date_col] = pd.to_datetime(df[date_col])
        
        # Extract time components
        df['year'] = df[date_col].dt.year
        df['month'] = df[date_col].dt.month
        df['quarter'] = df[date_col].dt.quarter
        df['day_of_year'] = df[date_col].dt.dayofyear
        df['week_of_year'] = df[date_col].dt.isocalendar().week
        df['day_of_week'] = df[date_col].dt.dayofweek
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        
        # Cyclical encoding for seasonality
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        df['day_of_year_sin'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
        df['day_of_year_cos'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
        
        # Holiday and harvest season indicators (simplified)
        df['is_harvest_season'] = df['month'].isin([9, 10, 11]).astype(int)
        df['is_planting_season'] = df['month'].isin([3, 4, 5]).astype(int)
        
        return df
    
    def create_volatility_features(self, df: pd.DataFrame, target_col: str, window: int = 30) -> pd.DataFrame:
        """Create volatility and risk features."""
        df = df.copy()
        
        # Price returns
        df[f'{target_col}_return'] = df[target_col].pct_change()
        df[f'{target_col}_log_return'] = np.log(df[target_col] / df[target_col].shift(1))
        
        # Rolling volatility
        df[f'{target_col}_volatility_{window}'] = df[f'{target_col}_return'].rolling(window=window).std()
        
        # Bollinger bands
        ma = df[target_col].rolling(window=window).mean()
        std = df[target_col].rolling(window=window).std()
        df[f'{target_col}_bb_upper'] = ma + (2 * std)
        df[f'{target_col}_bb_lower'] = ma - (2 * std)
        df[f'{target_col}_bb_position'] = (df[target_col] - df[f'{target_col}_bb_lower']) / (df[f'{target_col}_bb_upper'] - df[f'{target_col}_bb_lower'])
        
        # Price momentum
        df[f'{target_col}_momentum_5'] = df[target_col] / df[target_col].shift(5) - 1
        df[f'{target_col}_momentum_20'] = df[target_col] / df[target_col].shift(20) - 1
        
        return df
    
    def create_macro_features(self, df: pd.DataFrame, macro_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """Add macroeconomic features."""
        df = df.copy()
        
        # Merge with macro indicators
        for indicator_name, indicator_df in macro_data.items():
            df = pd.merge(df, indicator_df, on='date', how='left', suffixes=('', f'_{indicator_name}'))
        
        return df
    
    def create_weather_features(self, df: pd.DataFrame, weather_data: pd.DataFrame) -> pd.DataFrame:
        """Add weather and climate features."""
        df = df.copy()
        
        # Merge weather data
        df = pd.merge(df, weather_data, on='date', how='left')
        
        # Create weather anomaly features
        if 'rainfall' in df.columns:
            df['rainfall_ma_30'] = df['rainfall'].rolling(window=30).mean()
            df['rainfall_anomaly'] = df['rainfall'] - df['rainfall_ma_30']
            df['drought_indicator'] = (df['rainfall'] < df['rainfall'].quantile(0.2)).astype(int)
        
        if 'temperature' in df.columns:
            df['temperature_ma_30'] = df['temperature'].rolling(window=30).mean()
            df['temperature_anomaly'] = df['temperature'] - df['temperature_ma_30']
            df['extreme_heat'] = (df['temperature'] > df['temperature'].quantile(0.9)).astype(int)
        
        return df
    
    def create_supply_chain_features(self, df: pd.DataFrame, trade_data: pd.DataFrame = None) -> pd.DataFrame:
        """Create supply chain and trade features."""
        df = df.copy()
        
        if trade_data is not None:
            # Merge trade data
            df = pd.merge(df, trade_data, on='date', how='left')
            
            # Create trade indicators
            if 'imports' in df.columns and 'exports' in df.columns:
                df['trade_balance'] = df['exports'] - df['imports']
                df['import_dependency'] = df['imports'] / (df['imports'] + df['exports'])
                
                # Trade volatility
                df['import_volatility_30'] = df['imports'].rolling(window=30).std()
                df['export_volatility_30'] = df['exports'].rolling(window=30).std()
        
        return df
    
    def select_features(self, df: pd.DataFrame, target_col: str, max_features: int = 50) -> List[str]:
        """Select most important features using correlation and variance."""
        
        # Exclude non-feature columns
        exclude_cols = [target_col, 'date', 'commodity_id', 'market_id']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        # Remove features with low variance
        numeric_cols = df[feature_cols].select_dtypes(include=[np.number]).columns
        low_variance_cols = []
        
        for col in numeric_cols:
            if df[col].var() < 1e-6:  # Very low variance threshold
                low_variance_cols.append(col)
        
        feature_cols = [col for col in feature_cols if col not in low_variance_cols]
        
        # Calculate correlations with target
        correlations = {}
        for col in feature_cols:
            if col in numeric_cols:
                corr = abs(df[col].corr(df[target_col]))
                if not np.isnan(corr):
                    correlations[col] = corr
        
        # Select top features by correlation
        top_features = sorted(correlations.items(), key=lambda x: x[1], reverse=True)
        selected_features = [feat[0] for feat in top_features[:max_features]]
        
        logger.info(f"Selected {len(selected_features)} features from {len(feature_cols)} candidates")
        
        return selected_features
    
    def engineer_all_features(self, df: pd.DataFrame, target_col: str = 'price', 
                            macro_data: Dict = None, weather_data: pd.DataFrame = None,
                            trade_data: pd.DataFrame = None) -> pd.DataFrame:
        """Apply all feature engineering steps."""
        
        logger.info("Starting feature engineering pipeline")
        
        # Basic features
        df = self.create_lag_features(df, target_col, [1, 2, 3, 7, 14, 30])
        df = self.create_rolling_features(df, target_col, [7, 14, 30, 90])
        df = self.create_seasonal_features(df, 'date')
        df = self.create_volatility_features(df, target_col)
        
        # External data features
        if macro_data:
            df = self.create_macro_features(df, macro_data)
        
        if weather_data is not None:
            df = self.create_weather_features(df, weather_data)
        
        if trade_data is not None:
            df = self.create_supply_chain_features(df, trade_data)
        
        logger.info(f"Feature engineering complete. Dataset shape: {df.shape}")
        
        return df