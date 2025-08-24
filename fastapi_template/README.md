# ADIP - Agro-Processing Data Insights Portal

A comprehensive open-source data analytics portal delivering commodity pricing, supply chain insights, and efficiency benchmarks for the agro‑processing sector.

## 🌾 Overview

The Agro-Processing Data Insights Portal aggregates open datasets from FAO, World Bank, and national agricultural agencies to provide:

- **Interactive Analytics**: 5 Power BI dashboards with trends, price heatmaps, forecasts, risk maps, and benchmarks
- **Predictive Models**: Price forecasting and supply chain risk indicators using scikit-learn
- **Public API**: REST endpoints for prices, forecasts, benchmarks, metadata, and datasets
- **Data Transparency**: Open data catalog with quality metrics and documentation

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Data Sources  │    │   ETL Pipeline  │    │   Data Warehouse│
│                 │    │                 │    │                 │
│  • FAO          │───▶│  • Ingestion    │───▶│  • PostgreSQL   │
│  • World Bank   │    │  • Transform    │    │  • Star Schema  │
│  • National     │    │  • Quality      │    │  • Fact Tables  │
│    Agencies     │    │    Checks       │    │  • Dimensions   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                       │
┌─────────────────┐    ┌─────────────────┐           │
│   ML Models     │    │   FastAPI       │           │
│                 │    │                 │           │
│  • Forecasting  │◀───│  • REST API     │◀──────────┘
│  • Risk Index   │    │  • OpenAPI Docs │
│  • Benchmarks   │    │  • Rate Limiting│
└─────────────────┘    └─────────────────┘
                              │
┌─────────────────┐    ┌─────────────────┐
│  Power BI       │    │   Web Portal    │
│                 │    │                 │
│  • Dashboards   │◀───│  • Static Site  │
│  • Embedded     │    │  • Documentation│
│  • Reports      │    │  • API Explorer │
└─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL 12+
- Docker & Docker Compose
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/olachiamachukwu4-hub/ADIP.git
cd ADIP
```

2. **Set up environment**
```bash
cp .env.example .env
# Edit .env with your database credentials
```

3. **Start with Docker**
```bash
docker-compose up -d
```

4. **Initialize database**
```bash
python scripts/init_db.py
python etl/refresh_all.py
```

5. **Access the portal**
- Web Portal: http://localhost:8080
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## 📊 API Endpoints

| Endpoint | Description | Example |
|----------|-------------|---------|
| `/api/v1/commodities` | Commodity catalog | `GET /api/v1/commodities?category=cereals` |
| `/api/v1/markets` | Market information | `GET /api/v1/markets?country=Nigeria` |
| `/api/v1/prices` | Price data with trends | `GET /api/v1/prices?commodity_id=xxx&days=30` |
| `/api/v1/forecasts` | Price predictions | `GET /api/v1/forecasts?horizon=90` |
| `/api/v1/benchmarks` | Efficiency KPIs | `GET /api/v1/benchmarks?kpi=yield` |
| `/api/v1/datasets` | Data catalog | `GET /api/v1/datasets?format=csv` |
| `/health` | System health | `GET /health` |

## 📈 Dashboards

### 1. Commodity Trends
- Price/volume time series with filters
- YoY comparisons and volatility analysis

### 2. Price Heatmaps  
- Regional price comparisons
- Outlier detection and seasonal patterns

### 3. Forecasts
- 30/90/180-day price projections
- Model accuracy metrics and confidence intervals

### 4. Risk Maps
- Supply chain risk index (0-100)
- Driver analysis and alert system

### 5. Benchmarks
- Efficiency KPIs vs regional cohorts
- Yield, energy costs, wastage rates

## 🤖 Machine Learning

### Price Forecasting
- **Models**: Ridge Regression, Random Forest ensemble
- **Features**: Lagged prices, seasonality, macro indicators
- **Accuracy**: Target MAPE ≤ 12-20% for top commodities
- **Horizons**: 30, 90, 180-day forecasts

### Risk Analysis
- **Components**: Price volatility, supply tightness, macro shocks, weather, trade disruption
- **Index**: Weighted composite score (0-100)
- **Alerts**: Automated risk threshold notifications

## 🗄️ Data Sources

| Source | Data Type | Refresh | Coverage |
|---------|-----------|---------|----------|
| **FAOSTAT** | Production, trade, prices | Monthly | Global |
| **World Bank** | Commodity indices, macro | Monthly | Global |
| **National Agencies** | Market prices, stats | Weekly | Country-specific |
| **Supplementary** | Weather, FX rates | Daily | Regional |

## 🏢 Project Structure

```
ADIP/
├── app/                    # FastAPI application
│   ├── api/               # API endpoints
│   ├── core/              # Configuration & database
│   ├── models/            # SQLAlchemy models
│   ├── schemas/           # Pydantic schemas
│   ├── ml/                # Machine learning modules
│   └── data_ingestion/    # ETL pipelines
├── etl/                   # ETL scripts
├── seeds/                 # Sample data (CSV)
├── docs/                  # Documentation
├── portal/                # Static web portal
├── docker/                # Docker configurations
├── scripts/               # Utility scripts
└── tests/                 # Test suites
```

## 🔧 Development

### Running Tests
```bash
pytest tests/ -v
```

### Code Quality
```bash
black app/
flake8 app/
mypy app/
```

### Database Migrations
```bash
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

## 📚 Documentation

- [API Documentation](docs/api_documentation.md)
- [Data Dictionary](docs/data_dictionary.md)
- [Methodology](docs/methodology.md)
- [Deployment Guide](docs/deployment.md)

## 🔒 Security

- JWT authentication for admin endpoints
- API rate limiting (1000 req/hour)
- CORS protection
- Input validation and sanitization
- No PII collection

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/olachiamachukwu4-hub/ADIP/issues)
- **Documentation**: [Wiki](https://github.com/olachiamachukwu4-hub/ADIP/wiki)
- **Email**: support@agro-insights.org

## 🏆 Success Metrics

- **Data Coverage**: ≥10 core datasets refreshed on schedule
- **Performance**: API p75 ≤2.0s, dashboard embed ≤3.5s
- **Accuracy**: Forecast MAPE ≤12-20% for top commodities
- **Uptime**: ≥99.5% availability target
- **Quality**: Data completeness >80%, accuracy >85%

---

**Built with ❤️ for the global agro-processing community**# ADIP
# ADIP
