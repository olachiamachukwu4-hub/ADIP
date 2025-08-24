# Methodology - Agro-Processing Data Insights Portal

## Overview

This document describes the methodology, algorithms, and analytical approaches used in the Agro-Processing Data Insights Portal (ADIP) for data collection, processing, modeling, and insights generation.

## Data Collection Methodology

### 1. Data Source Selection

**Primary Criteria:**
- **Coverage**: Global and regional agricultural data
- **Quality**: Reputable organizations with quality standards
- **Accessibility**: Open data APIs or structured formats
- **Timeliness**: Regular updates with reasonable frequency
- **Completeness**: Comprehensive commodity and market coverage

**Selected Sources:**

| Source | Coverage | Update Frequency | Data Types |
|--------|----------|------------------|------------|
| **FAOSTAT** | Global | Monthly | Production, trade, prices, supply utilization |
| **World Bank** | Global | Monthly | Commodity price indices, macro indicators |
| **National Agencies** | Country-specific | Weekly/Daily | Market prices, local production data |
| **Weather APIs** | Regional | Daily | Temperature, precipitation, climate indices |
| **Exchange Rate APIs** | Global | Daily | Currency conversion rates |

### 2. Data Extraction Process

**ETL Pipeline Architecture:**
```
Source APIs → Rate Limiting → Data Validation → Raw Storage → 
Transformation → Quality Checks → Star Schema Loading → Cache Invalidation
```

**Extraction Strategies:**
- **Incremental Updates**: Only fetch new/modified records
- **Full Refresh**: Complete dataset reload for small tables
- **Change Data Capture**: Track changes in source systems
- **Fallback Mechanisms**: Alternative sources for critical data

**Quality Gates:**
- Schema validation against expected structure
- Business rule validation (e.g., positive prices)
- Completeness checks (required fields populated)
- Outlier detection using statistical methods
- Cross-reference validation between sources

## Data Processing Methodology

### 1. Data Normalization

**Commodity Mapping:**
- Standardize commodity names using FAO commodity codes
- Map local commodity names to international standards
- Handle commodity variants and quality grades
- Maintain traceability to original source classifications

**Geographic Standardization:**
- ISO 3166 country codes for countries
- Administrative boundary standardization (GADM)
- Market location geocoding with coordinate validation
- Regional grouping based on economic/agricultural zones

**Unit Standardization:**
- Convert all quantities to metric system (kg, tonnes)
- Standardize price units (per kg, per tonne)
- Handle mixed units within single commodities
- Maintain original units for traceability

### 2. Currency Conversion

**Exchange Rate Management:**
- Daily exchange rates from reliable sources (IMF, Central Banks)
- Historical rate reconstruction for missing periods
- Cross-rate calculation for uncommon currency pairs
- Real exchange rate adjustments using CPI data

**Price Normalization Process:**
```python
def normalize_price(local_price, currency_from, currency_to='USD', date):
    """Convert price to target currency using historical rates"""
    if currency_from == currency_to:
        return local_price
    
    rate = get_exchange_rate(currency_from, currency_to, date)
    if not rate:
        rate = calculate_cross_rate(currency_from, currency_to, date)
    
    return local_price * rate
```

### 3. Data Quality Framework

**Quality Dimensions:**

1. **Completeness** = (Non-null values / Total values) × 100
2. **Accuracy** = (Values passing business rules / Total values) × 100  
3. **Consistency** = (Consistent format values / Total values) × 100
4. **Validity** = (Values within expected ranges / Total values) × 100
5. **Timeliness** = max(0, 1 - (Days since last update / Expected frequency))

**Quality Score Calculation:**
```
Overall Quality Score = (
    0.3 × Completeness + 
    0.3 × Accuracy + 
    0.2 × Consistency + 
    0.15 × Validity + 
    0.05 × Timeliness
)
```

**Outlier Detection:**
- **Statistical Method**: Values beyond 3 standard deviations
- **IQR Method**: Values beyond Q1 - 1.5×IQR or Q3 + 1.5×IQR
- **Price Change Method**: Daily changes >500% flagged for review
- **Seasonal Adjustment**: Account for known seasonal patterns

## Predictive Analytics Methodology

### 1. Price Forecasting Models

**Feature Engineering:**

```python
def create_features(price_data, commodity_id, market_id):
    features = pd.DataFrame()
    
    # Lag features (1-30 days)
    for lag in [1, 2, 3, 7, 14, 21, 30]:
        features[f'price_lag_{lag}'] = price_data['price'].shift(lag)
    
    # Rolling statistics (7, 14, 30, 90 days)
    for window in [7, 14, 30, 90]:
        features[f'price_mean_{window}'] = price_data['price'].rolling(window).mean()
        features[f'price_std_{window}'] = price_data['price'].rolling(window).std()
        features[f'price_min_{window}'] = price_data['price'].rolling(window).min()
        features[f'price_max_{window}'] = price_data['price'].rolling(window).max()
    
    # Volatility features
    features['volatility_7d'] = price_data['price'].pct_change().rolling(7).std()
    features['volatility_30d'] = price_data['price'].pct_change().rolling(30).std()
    
    # Seasonal features
    features['month'] = price_data.index.month
    features['quarter'] = price_data.index.quarter
    features['day_of_year'] = price_data.index.dayofyear
    features['is_harvest_season'] = get_harvest_season(commodity_id, features['month'])
    
    # Cyclical encoding
    features['month_sin'] = np.sin(2 * np.pi * features['month'] / 12)
    features['month_cos'] = np.cos(2 * np.pi * features['month'] / 12)
    
    # External factors (when available)
    features['crude_oil_price'] = get_crude_oil_price(price_data.index)
    features['exchange_rate'] = get_exchange_rate(market_id, price_data.index)
    features['weather_index'] = get_weather_index(market_id, price_data.index)
    
    return features
```

**Model Selection Strategy:**

1. **Simple Models** (baseline):
   - Naive forecast (last known price)
   - Simple moving average
   - Linear trend extrapolation

2. **Statistical Models**:
   - ARIMA (Auto-Regressive Integrated Moving Average)
   - Seasonal ARIMA (SARIMA)
   - Exponential Smoothing (Holt-Winters)

3. **Machine Learning Models**:
   - Ridge Regression (L2 regularization)
   - Random Forest Ensemble
   - Gradient Boosting (XGBoost)
   - Support Vector Regression

**Model Evaluation:**

**Time Series Cross-Validation:**
```python
def time_series_cv(data, model, train_size=365, test_size=30, step=7):
    """
    Rolling window cross-validation for time series
    """
    scores = []
    
    for i in range(train_size, len(data) - test_size, step):
        train_data = data[i-train_size:i]
        test_data = data[i:i+test_size]
        
        model.fit(train_data)
        predictions = model.predict(test_data)
        
        mape = calculate_mape(test_data, predictions)
        scores.append(mape)
    
    return np.mean(scores), np.std(scores)
```

**Performance Metrics:**
- **MAPE** (Mean Absolute Percentage Error): Primary metric for model selection
- **RMSE** (Root Mean Square Error): Penalizes large errors
- **MAE** (Mean Absolute Error): Robust to outliers
- **Directional Accuracy**: Percentage of correct trend predictions

**Target MAPE Thresholds:**
- **Excellent**: MAPE ≤ 10%
- **Good**: MAPE 10-15%
- **Acceptable**: MAPE 15-20%
- **Poor**: MAPE > 20%

### 2. Risk Analysis Methodology

**Supply Chain Risk Index Components:**

1. **Price Volatility Risk** (30% weight)
   ```
   Volatility_Risk = (30-day rolling std / 30-day rolling mean) × 100
   ```

2. **Supply Tightness Risk** (25% weight)
   ```
   Supply_Risk = max(0, (Consumption - Production) / Consumption × 100)
   ```

3. **Weather Risk** (20% weight)
   ```
   Weather_Risk = Deviation from normal rainfall/temperature patterns
   ```

4. **Trade Disruption Risk** (15% weight)
   ```
   Trade_Risk = (Import dependency × Political stability index)
   ```

5. **Macro Economic Risk** (10% weight)
   ```
   Macro_Risk = (Inflation rate + Currency volatility) / 2
   ```

**Risk Index Calculation:**
```python
def calculate_risk_index(commodity_id, region, date):
    components = {
        'price_volatility': get_price_volatility_risk(commodity_id, region, date),
        'supply_tightness': get_supply_risk(commodity_id, region, date),
        'weather': get_weather_risk(commodity_id, region, date),
        'trade_disruption': get_trade_risk(commodity_id, region, date),
        'macro_economic': get_macro_risk(region, date)
    }
    
    weights = {
        'price_volatility': 0.30,
        'supply_tightness': 0.25,
        'weather': 0.20,
        'trade_disruption': 0.15,
        'macro_economic': 0.10
    }
    
    risk_index = sum(components[k] * weights[k] for k in components.keys())
    return min(100, max(0, risk_index))  # Bounded 0-100
```

**Risk Categories:**
- **Low Risk**: 0-30
- **Medium Risk**: 31-60
- **High Risk**: 61-80
- **Critical Risk**: 81-100

## Dashboard and Analytics Methodology

### 1. Dashboard Design Principles

**User-Centered Design:**
- Target audience: Agricultural analysts, traders, policymakers
- Key questions: What are current prices? How will prices move? What are the risks?
- Progressive disclosure: High-level overview → detailed analysis
- Mobile-responsive design for field usage

**Visual Design Standards:**
- Color palette optimized for accessibility (colorblind-friendly)
- Consistent chart types across similar data
- Clear legends and axis labels
- Interactive tooltips with context

### 2. Key Performance Indicators (KPIs)

**Price Metrics:**
- Current price vs. historical average
- Price volatility (30-day rolling standard deviation)
- Price trend direction and strength
- Seasonal price patterns

**Market Intelligence:**
- Market concentration (HHI index)
- Cross-market price correlations
- Regional price premiums/discounts
- Market integration indicators

**Forecast Performance:**
- Model accuracy (MAPE) by commodity and horizon
- Prediction confidence intervals
- Forecast bias analysis
- Model performance trends over time

### 3. Benchmark Methodology

**Efficiency Benchmarking:**

1. **Yield Benchmarks**
   ```python
   def calculate_yield_benchmark(commodity_id, region, year):
       regional_yields = get_yield_data(commodity_id, region, year)
       
       percentiles = {
           'p25': np.percentile(regional_yields, 25),
           'p50': np.percentile(regional_yields, 50),  # median
           'p75': np.percentile(regional_yields, 75),
           'p90': np.percentile(regional_yields, 90)
       }
       
       return {
           'benchmarks': percentiles,
           'sample_size': len(regional_yields),
           'best_practice': percentiles['p90']
       }
   ```

2. **Cost Efficiency Benchmarks**
   - Energy cost per unit processed
   - Labor productivity (output per worker-hour)
   - Water usage efficiency
   - Post-harvest loss rates

3. **Quality Benchmarks**
   - Moisture content standards
   - Contamination rates
   - Processing time efficiency
   - Storage loss percentages

## Model Validation and Monitoring

### 1. Model Performance Monitoring

**Continuous Validation:**
- Weekly model performance assessment
- Drift detection using statistical tests
- Feature importance stability monitoring
- Prediction interval calibration checks

**Automated Alerts:**
- MAPE increases >5% from baseline
- Prediction confidence drops <80%
- Feature importance changes >20%
- Missing data rates increase >10%

### 2. Model Retraining Strategy

**Retraining Triggers:**
- Performance degradation beyond thresholds
- New data availability (minimum 30 days)
- Seasonal pattern changes
- Market structure changes

**Retraining Process:**
```python
def retrain_model_pipeline(commodity_id, market_id):
    # 1. Data preparation
    latest_data = fetch_latest_data(commodity_id, market_id)
    features = create_features(latest_data)
    
    # 2. Model training
    models = train_multiple_models(features)
    
    # 3. Model selection
    best_model = select_best_model(models, validation_data)
    
    # 4. Performance validation
    if validate_model_performance(best_model):
        deploy_model(best_model, commodity_id, market_id)
        log_model_deployment(best_model.version, performance_metrics)
    else:
        alert_model_team("Model performance validation failed")
```

## Data Privacy and Ethics

### 1. Data Governance

**Privacy Principles:**
- No personally identifiable information collected
- Aggregated market data only
- Transparent data sources and usage
- Compliance with data protection regulations

**Ethical Considerations:**
- Fair access to agricultural market information
- Avoiding market manipulation through responsible disclosure
- Supporting smallholder farmers with accessible insights
- Balancing commercial and public interest

### 2. Algorithmic Transparency

**Model Explainability:**
- Feature importance reporting for all models
- Confidence intervals for all predictions
- Model performance metrics publicly available
- Regular model audit and documentation

**Bias Mitigation:**
- Geographic bias assessment in training data
- Market size bias correction in aggregations
- Temporal bias checks for seasonal patterns
- Regular fairness audits across regions

---

*This methodology document is regularly updated as our analytical approaches evolve. Last updated: August 24, 2024*