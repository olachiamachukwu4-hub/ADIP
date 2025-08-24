# API Documentation - Agro-Processing Data Insights Portal

## Overview

The ADIP REST API provides programmatic access to agricultural commodity data, price forecasts, market intelligence, and efficiency benchmarks. The API follows RESTful principles and returns JSON responses.

**Base URL:** `https://api.agro-insights.org/api/v1`  
**Authentication:** API Key (optional for public endpoints)  
**Rate Limiting:** 1000 requests/hour per IP  

## Authentication

For higher rate limits and premium features, include your API key in the header:

```bash
curl -H "X-API-Key: your-api-key" https://api.agro-insights.org/api/v1/commodities
```

## Common Parameters

Most list endpoints support these query parameters:

- `skip` (int): Number of records to skip (pagination)
- `limit` (int): Maximum records to return (max 1000)
- `search` (string): Text search in relevant fields
- `sort` (string): Sort field and direction (e.g., `name:asc`)

## Endpoints

### 1. Commodities

#### GET /commodities
Get list of commodities with filtering options.

**Parameters:**
- `category` (string): Filter by commodity category
- `search` (string): Search in commodity name/description
- `unit` (string): Filter by unit of measure

**Example:**
```bash
curl "https://api.agro-insights.org/api/v1/commodities?category=cereals&limit=10"
```

**Response:**
```json
{
  "items": [
    {
      "commodity_id": "550e8400-e29b-41d4-a716-446655440001",
      "name": "Maize",
      "category": "Cereals",
      "grade": "Grade 1",
      "hs_code": "1005",
      "description": "Yellow corn for feed and food",
      "unit_of_measure": "kg",
      "market_count": 15,
      "price_points": 1250,
      "latest_price": 0.28,
      "price_currency": "USD"
    }
  ],
  "total": 25,
  "page": 1,
  "size": 10,
  "pages": 3,
  "has_next": true,
  "has_prev": false
}
```

#### GET /commodities/{commodity_id}
Get detailed information about a specific commodity.

#### GET /commodities/categories/list
Get list of all commodity categories.

### 2. Markets

#### GET /markets
Get list of markets with filtering options.

**Parameters:**
- `country` (string): Filter by country
- `market_type` (string): Filter by market type (wholesale, retail, farmgate)
- `active_only` (bool): Only return active markets (default: true)

**Example:**
```bash
curl "https://api.agro-insights.org/api/v1/markets?country=Nigeria&market_type=wholesale"
```

#### GET /markets/{market_id}
Get detailed information about a specific market.

#### GET /markets/countries/list
Get list of all countries with markets.

### 3. Prices

#### GET /prices
Get commodity prices with filtering and analysis options.

**Parameters:**
- `commodity_id` (UUID): Filter by commodity
- `market_id` (UUID): Filter by market
- `start_date` (date): Start date (YYYY-MM-DD)
- `end_date` (date): End date (YYYY-MM-DD)
- `currency` (string): Filter by currency code
- `exclude_outliers` (bool): Exclude outlier prices (default: true)

**Example:**
```bash
curl "https://api.agro-insights.org/api/v1/prices?commodity_id=550e8400-e29b-41d4-a716-446655440001&start_date=2024-01-01&end_date=2024-08-24"
```

#### GET /prices/trends
Get price trend analysis for a commodity.

**Parameters:**
- `commodity_id` (UUID, required): Commodity to analyze
- `market_id` (UUID, optional): Specific market
- `period_days` (int): Analysis period in days (30-1825)

**Response includes:**
- Statistical analysis (min, max, average, median)
- Volatility calculations
- Trend direction and strength
- Time series data points

#### GET /prices/latest
Get latest prices for commodities.

### 4. Forecasts

#### GET /forecasts
Get price forecasts with filtering options.

**Parameters:**
- `commodity_id` (UUID): Filter by commodity
- `market_id` (UUID): Filter by market
- `horizon_days` (int): Forecast horizon (30, 90, 180)
- `model_name` (string): Filter by model name
- `min_confidence` (float): Minimum confidence level

#### GET /forecasts/latest
Get latest forecasts for a commodity across different horizons.

**Parameters:**
- `commodity_id` (UUID, required): Commodity to forecast
- `market_id` (UUID, optional): Specific market
- `horizons` (list[int]): Forecast horizons in days

**Example Response:**
```json
{
  "commodity_id": "550e8400-e29b-41d4-a716-446655440001",
  "forecasts": [
    {
      "horizon_days": 30,
      "predicted_price": 0.29,
      "lower_bound": 0.26,
      "upper_bound": 0.32,
      "confidence_level": 0.95,
      "model_name": "RandomForest",
      "backtest_mape": 12.5
    }
  ]
}
```

#### GET /forecasts/performance
Get forecast model performance statistics.

### 5. Benchmarks

#### GET /benchmarks
Get efficiency benchmarks and KPIs.

**Parameters:**
- `commodity_id` (UUID): Filter by commodity
- `region` (string): Filter by region
- `kpi_name` (string): Filter by KPI (yield, energy_cost, wastage_rate)
- `year` (int): Filter by year

#### GET /benchmarks/comparison
Compare benchmark performance across regions.

**Parameters:**
- `commodity_id` (UUID, required): Commodity to compare
- `kpi_name` (string, required): KPI to compare
- `regions` (list[string], required): Regions to compare
- `year` (int, optional): Year for comparison

### 6. Datasets

#### GET /datasets
Get data catalog with quality metrics.

**Parameters:**
- `category` (string): Dataset category (prices, trade, production)
- `source_id` (UUID): Filter by data source
- `is_active` (bool): Filter by active status
- `search` (string): Search in title/description

#### GET /datasets/{dataset_id}
Get detailed dataset information including quality history.

#### GET /datasets/quality-summary
Get overall data quality summary across all datasets.

### 7. Analytics

#### GET /analytics/summary
Get high-level analytics summary for dashboard.

#### GET /analytics/risk-dashboard
Get supply chain risk dashboard data.

**Parameters:**
- `region` (string): Filter by region
- `commodity_id` (UUID): Filter by commodity
- `risk_threshold` (float): Risk threshold (0-100)

#### GET /analytics/market-intelligence
Get comprehensive market intelligence for a commodity.

**Parameters:**
- `commodity_id` (UUID, required): Commodity to analyze
- `period_days` (int): Analysis period (30-365)

## Error Handling

The API uses standard HTTP status codes:

- `200` - Success
- `400` - Bad Request (invalid parameters)
- `401` - Unauthorized (invalid API key)
- `404` - Not Found
- `429` - Too Many Requests (rate limit exceeded)
- `500` - Internal Server Error

**Error Response Format:**
```json
{
  "success": false,
  "error_code": "COMMODITY_NOT_FOUND",
  "message": "Commodity with ID 123 not found",
  "timestamp": "2024-08-24T10:30:00Z"
}
```

## Rate Limiting

**Default Limits:**
- 100 requests per minute
- 1000 requests per hour
- 10000 requests per day

**Headers:**
- `X-RateLimit-Remaining`: Requests remaining in current window
- `X-RateLimit-Reset`: Time when rate limit resets

## Data Formats

**Date Format:** ISO 8601 (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ)  
**Currency Codes:** ISO 4217 (USD, NGN, KES, etc.)  
**UUIDs:** Standard UUID format  
**Coordinates:** Decimal degrees (latitude, longitude)  

## Examples

### Get maize prices in Nigeria for the last 30 days
```bash
curl "https://api.agro-insights.org/api/v1/prices?commodity_name=maize&country=Nigeria&days=30"
```

### Get price forecasts for wheat
```bash
curl "https://api.agro-insights.org/api/v1/forecasts/latest?commodity_name=wheat&horizons=30,90,180"
```

### Compare yield benchmarks across regions
```bash
curl "https://api.agro-insights.org/api/v1/benchmarks/comparison?commodity_name=rice&kpi=yield&regions=West Africa,East Africa"
```

## SDKs and Libraries

- **Python:** `pip install adip-client`
- **JavaScript:** `npm install adip-api-client`
- **R:** `install.packages("adip")`

## OpenAPI Specification

Complete OpenAPI 3.0 specification available at:
- Interactive docs: `/docs`
- JSON specification: `/api/v1/openapi.json`
- ReDoc documentation: `/redoc`

## Support

- **Documentation:** https://docs.agro-insights.org
- **Issues:** https://github.com/olachiamachukwu4-hub/ADIP/issues
- **Email:** api-support@agro-insights.org