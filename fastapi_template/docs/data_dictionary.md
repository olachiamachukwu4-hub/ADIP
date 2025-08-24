# Data Dictionary - Agro-Processing Data Insights Portal

## Overview

This document describes the data model, table structures, and field definitions used in the Agro-Processing Data Insights Portal (ADIP). The system uses a star schema design optimized for analytical queries and reporting.

## Star Schema Design

```
                    ┌─────────────────┐
                    │   DimCommodity  │
                    │  commodity_id   │◄─┐
                    │  name           │  │
                    │  category       │  │
                    └─────────────────┘  │
                                         │
    ┌─────────────────┐                 │    ┌─────────────────┐
    │   DimMarket     │                 │    │   FactPrice     │
    │   market_id     │◄────────────────┼────┤   price_id      │
    │   country       │                 │    │   date          │
    │   market_name   │                 │    │   commodity_id  │
    └─────────────────┘                 │    │   market_id     │
                                        │    │   price         │
    ┌─────────────────┐                 │    │   currency_code │
    │   DimCurrency   │                 │    │   source_id     │
    │   currency_code │◄────────────────┼────┤   quality_score │
    │   name          │                 │    └─────────────────┘
    │   symbol        │                 │
    └─────────────────┘                 │
                                        │
    ┌─────────────────┐                 │
    │   DimSource     │                 │
    │   source_id     │◄────────────────┘
    │   name          │
    │   organization  │
    └─────────────────┘
```

## Dimension Tables

### DimCommodity
Master data for agricultural commodities.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| commodity_id | UUID | Primary key | 550e8400-e29b-41d4-a716-446655440001 |
| name | VARCHAR(255) | Commodity name | "Maize" |
| category | VARCHAR(100) | Commodity category | "Cereals" |
| grade | VARCHAR(50) | Quality grade | "Grade 1" |
| hs_code | VARCHAR(20) | Harmonized System code | "1005" |
| description | TEXT | Detailed description | "Yellow corn for feed and food" |
| unit_of_measure | VARCHAR(20) | Standard unit | "kg" |
| created_at | TIMESTAMP | Record creation time | 2024-08-24 10:30:00+00 |
| updated_at | TIMESTAMP | Last update time | 2024-08-24 15:45:00+00 |

**Categories:**
- Cereals (wheat, maize, rice, barley)
- Oilseeds (soybeans, groundnuts, sunflower)
- Roots and Tubers (cassava, yam, potato)
- Cash Crops (cocoa, coffee, cotton)
- Oils (palm oil, vegetable oil)
- Livestock Products (milk, meat, eggs)

### DimMarket
Market and location reference data.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| market_id | UUID | Primary key | 660e8400-e29b-41d4-a716-446655440001 |
| country | VARCHAR(100) | Country name | "Nigeria" |
| admin1 | VARCHAR(100) | State/Province | "Lagos" |
| admin2 | VARCHAR(100) | County/District | "Lagos Island" |
| market_name | VARCHAR(255) | Market name | "Lagos Commodity Exchange" |
| market_type | VARCHAR(50) | Market type | "wholesale" |
| latitude | FLOAT | Geographic latitude | 6.4541 |
| longitude | FLOAT | Geographic longitude | 3.3947 |
| is_active | BOOLEAN | Market status | true |
| created_at | TIMESTAMP | Record creation time | 2024-08-24 10:30:00+00 |
| updated_at | TIMESTAMP | Last update time | 2024-08-24 15:45:00+00 |

**Market Types:**
- wholesale: Wholesale markets and exchanges
- retail: Retail markets and stores  
- farmgate: Direct from farm purchases
- export: Export terminals and ports
- processing: Processing plant purchases

### DimCurrency
Currency reference data.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| currency_code | VARCHAR(3) | ISO 4217 code (PK) | "USD" |
| name | VARCHAR(100) | Currency name | "US Dollar" |
| iso_numeric | VARCHAR(3) | ISO numeric code | "840" |
| symbol | VARCHAR(10) | Currency symbol | "$" |
| decimal_places | INTEGER | Decimal precision | 2 |
| is_active | BOOLEAN | Currency status | true |
| created_at | TIMESTAMP | Record creation time | 2024-08-24 10:30:00+00 |

### DimSource
Data source metadata.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| source_id | UUID | Primary key | 770e8400-e29b-41d4-a716-446655440001 |
| name | VARCHAR(255) | Source name | "FAOSTAT" |
| organization | VARCHAR(255) | Organization | "Food and Agriculture Organization" |
| license | VARCHAR(100) | Data license | "CC BY 4.0" |
| url | VARCHAR(500) | Source URL | "https://www.fao.org/faostat" |
| api_endpoint | VARCHAR(500) | API endpoint | "https://fenixservices.fao.org/faostat/api/v1" |
| refresh_frequency | VARCHAR(20) | Update frequency | "monthly" |
| is_active | BOOLEAN | Source status | true |
| created_at | TIMESTAMP | Record creation time | 2024-08-24 10:30:00+00 |
| updated_at | TIMESTAMP | Last update time | 2024-08-24 15:45:00+00 |

## Fact Tables

### FactPrice
Commodity price data with quality indicators.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| id | UUID | Primary key | 880e8400-e29b-41d4-a716-446655440001 |
| date | DATE | Price date | 2024-08-24 |
| commodity_id | UUID | Foreign key to DimCommodity | 550e8400-e29b-41d4-a716-446655440001 |
| market_id | UUID | Foreign key to DimMarket | 660e8400-e29b-41d4-a716-446655440001 |
| price | NUMERIC(12,4) | Price in local currency | 450.0000 |
| currency_code | VARCHAR(3) | Foreign key to DimCurrency | "NGN" |
| unit | VARCHAR(20) | Price unit | "kg" |
| price_usd | NUMERIC(12,4) | Price normalized to USD | 0.2800 |
| source_id | UUID | Foreign key to DimSource | 770e8400-e29b-41d4-a716-446655440001 |
| quality_score | NUMERIC(3,2) | Data quality score (0-1) | 0.95 |
| is_outlier | BOOLEAN | Outlier flag | false |
| created_at | TIMESTAMP | Record creation time | 2024-08-24 10:30:00+00 |

### FactForecast
Price forecast results with confidence intervals.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| id | UUID | Primary key | cc0e8400-e29b-41d4-a716-446655440001 |
| forecast_date | DATE | When forecast was made | 2024-08-24 |
| target_date | DATE | Forecast target date | 2024-09-23 |
| horizon_days | INTEGER | Forecast horizon | 30 |
| commodity_id | UUID | Foreign key to DimCommodity | 550e8400-e29b-41d4-a716-446655440001 |
| market_id | UUID | Foreign key to DimMarket | 660e8400-e29b-41d4-a716-446655440001 |
| predicted_price | NUMERIC(12,4) | Predicted price | 0.2950 |
| lower_bound | NUMERIC(12,4) | Lower confidence bound | 0.2600 |
| upper_bound | NUMERIC(12,4) | Upper confidence bound | 0.3200 |
| confidence_level | NUMERIC(3,2) | Confidence level | 0.95 |
| model_name | VARCHAR(100) | Model identifier | "RandomForest_v2.1" |
| model_version | VARCHAR(50) | Model version | "2.1.0" |
| feature_importance | JSON | Feature importance scores | {"price_lag_7": 0.35, "seasonality": 0.22} |
| backtest_mape | NUMERIC(5,2) | Backtest MAPE % | 12.50 |
| backtest_rmse | NUMERIC(12,4) | Backtest RMSE | 0.0350 |
| created_at | TIMESTAMP | Record creation time | 2024-08-24 10:30:00+00 |

## Metadata Tables

### DatasetCatalog
Data catalog and lineage tracking.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| dataset_id | UUID | Primary key | dd0e8400-e29b-41d4-a716-446655440001 |
| name | VARCHAR(255) | Dataset name | "Nigeria Wholesale Prices" |
| description | TEXT | Dataset description | "Daily wholesale prices from major Nigerian markets" |
| category | VARCHAR(100) | Dataset category | "prices" |
| source_id | UUID | Foreign key to DimSource | 770e8400-e29b-41d4-a716-446655440001 |
| table_name | VARCHAR(100) | Target table | "fact_price" |
| file_format | VARCHAR(20) | Source format | "csv" |
| file_size_mb | NUMERIC(10,2) | File size | 45.67 |
| record_count | INTEGER | Number of records | 125000 |
| date_range_start | DATE | Data start date | 2020-01-01 |
| date_range_end | DATE | Data end date | 2024-08-24 |
| refresh_frequency | VARCHAR(20) | Update frequency | "daily" |
| last_refresh | TIMESTAMP | Last update | 2024-08-24 02:15:00+00 |
| next_refresh | TIMESTAMP | Next scheduled update | 2024-08-25 02:15:00+00 |
| is_active | BOOLEAN | Dataset status | true |
| tags | JSON | Metadata tags | ["prices", "nigeria", "wholesale"] |
| schema_version | VARCHAR(20) | Schema version | "1.2" |
| created_at | TIMESTAMP | Record creation time | 2024-08-24 10:30:00+00 |
| updated_at | TIMESTAMP | Last update time | 2024-08-24 15:45:00+00 |

### QualityCheck
Data quality monitoring and metrics.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| check_id | UUID | Primary key | ee0e8400-e29b-41d4-a716-446655440001 |
| dataset_id | UUID | Foreign key to DatasetCatalog | dd0e8400-e29b-41d4-a716-446655440001 |
| check_date | DATE | Quality check date | 2024-08-24 |
| completeness_score | NUMERIC(3,2) | Completeness (0-1) | 0.98 |
| accuracy_score | NUMERIC(3,2) | Accuracy (0-1) | 0.92 |
| consistency_score | NUMERIC(3,2) | Consistency (0-1) | 0.95 |
| validity_score | NUMERIC(3,2) | Validity (0-1) | 0.88 |
| overall_score | NUMERIC(3,2) | Overall quality (0-1) | 0.93 |
| null_count | INTEGER | Number of null values | 150 |
| duplicate_count | INTEGER | Number of duplicates | 25 |
| outlier_count | INTEGER | Number of outliers | 78 |
| total_records | INTEGER | Total records checked | 12500 |
| issues_detected | JSON | Detailed issues | ["Missing prices for 5 commodities", "3 negative price values"] |
| recommendations | JSON | Quality recommendations | ["Validate negative prices", "Fill missing data"] |
| created_at | TIMESTAMP | Record creation time | 2024-08-24 10:30:00+00 |

## Data Quality Framework

### Quality Dimensions

1. **Completeness** (0-1 score)
   - Missing value percentage
   - Required field population
   - Coverage across time periods

2. **Accuracy** (0-1 score)
   - Value range validation
   - Business rule compliance
   - Cross-reference validation

3. **Consistency** (0-1 score)
   - Format standardization
   - Unit consistency
   - Reference data alignment

4. **Validity** (0-1 score)
   - Data type validation
   - Format compliance
   - Constraint satisfaction

5. **Timeliness** (0-1 score)
   - Data freshness
   - Update frequency compliance
   - Lag from source publication

### Quality Thresholds

| Quality Dimension | Excellent | Good | Fair | Poor |
|-------------------|-----------|------|------|------|
| Completeness | ≥95% | 90-94% | 80-89% | <80% |
| Accuracy | ≥95% | 90-94% | 85-89% | <85% |
| Consistency | ≥98% | 95-97% | 90-94% | <90% |
| Validity | ≥99% | 95-98% | 90-94% | <90% |
| Overall Score | ≥95% | 90-94% | 85-89% | <85% |

## Business Rules

### Price Data Validation
- Prices must be positive numbers
- Price changes >500% in 1 day flagged as outliers
- Currency codes must exist in DimCurrency
- Dates cannot be in the future
- Unit of measure must match commodity definition

### Market Data Rules
- Geographic coordinates must be valid (lat: -90 to 90, lon: -180 to 180)
- Market types must be from approved list
- Country names standardized to ISO 3166

### Forecast Validation
- Forecast horizon must be 1-365 days
- Confidence levels between 0.5 and 0.99
- MAPE values should be 0-100%
- Model names must follow naming convention

## Data Lineage

### Source Systems
1. **FAOSTAT** → Raw data extraction → Data validation → Star schema loading
2. **World Bank** → API ingestion → Currency conversion → Fact table insertion
3. **National Agencies** → File uploads → Quality checks → Dimension updates

### Processing Flow
```
Raw Data → Validation → Transformation → Quality Checks → Loading → Indexing → Caching
```

### Audit Trail
- All data changes logged with timestamps
- Source system references maintained
- Processing metadata captured
- Quality scores tracked over time

## Performance Considerations

### Indexing Strategy
- Primary keys: B-tree indexes
- Foreign keys: B-tree indexes  
- Date columns: B-tree indexes
- Search fields: GIN indexes for text search
- Composite indexes on frequently filtered combinations

### Partitioning
- FactPrice partitioned by year
- FactForecast partitioned by forecast_date
- Archive old data (>5 years) to separate tables

### Query Optimization
- Materialized views for common aggregations
- Column store indexes for analytical queries
- Query result caching for frequently accessed data

---

*This data dictionary is maintained as part of the ADIP documentation. Last updated: August 24, 2024*