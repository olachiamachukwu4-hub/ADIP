#!/usr/bin/env python3
"""
Database initialization script for ADIP
Creates tables, loads seed data, and sets up initial configuration
"""

import sys
import csv
import logging
from pathlib import Path
from datetime import datetime
import uuid

# Add app to path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.base import Base
from app.models.dimensions import DimCommodity, DimMarket, DimCurrency, DimSource
from app.models.facts import FactPrice, FactForecast
from app.models.metadata import DatasetCatalog

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_database_tables():
    """Create all database tables."""
    logger.info("Creating database tables...")
    
    engine = create_engine(settings.get_database_url())
    Base.metadata.create_all(bind=engine)
    
    logger.info("Database tables created successfully")
    return engine

def load_seed_data(engine):
    """Load seed data from CSV files."""
    logger.info("Loading seed data...")
    
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Load currencies first
        logger.info("Loading currency data...")
        currencies = [
            {'currency_code': 'USD', 'name': 'US Dollar', 'symbol': '$', 'decimal_places': 2},
            {'currency_code': 'NGN', 'name': 'Nigerian Naira', 'symbol': '₦', 'decimal_places': 2},
            {'currency_code': 'KES', 'name': 'Kenyan Shilling', 'symbol': 'KSh', 'decimal_places': 2},
            {'currency_code': 'ZAR', 'name': 'South African Rand', 'symbol': 'R', 'decimal_places': 2},
            {'currency_code': 'GHS', 'name': 'Ghanaian Cedi', 'symbol': '₵', 'decimal_places': 2},
            {'currency_code': 'EUR', 'name': 'Euro', 'symbol': '€', 'decimal_places': 2},
        ]
        
        for curr_data in currencies:
            currency = DimCurrency(**curr_data)
            session.merge(currency)
        
        # Load data sources
        logger.info("Loading data sources...")
        sources = [
            {
                'name': 'FAOSTAT',
                'organization': 'Food and Agriculture Organization',
                'license': 'CC BY 4.0',
                'url': 'https://www.fao.org/faostat',
                'refresh_frequency': 'monthly'
            },
            {
                'name': 'World Bank',
                'organization': 'World Bank Group',
                'license': 'CC BY 4.0',
                'url': 'https://data.worldbank.org',
                'refresh_frequency': 'monthly'
            }
        ]
        
        source_ids = {}
        for source_data in sources:
            source = DimSource(**source_data)
            session.add(source)
            session.flush()
            source_ids[source_data['name']] = source.source_id
        
        # Load CSV data
        seed_dir = Path(__file__).parent.parent / 'seeds'
        
        # Load commodities
        load_csv_data(session, seed_dir / 'commodities.csv', DimCommodity, 'commodity_id')
        
        # Load markets
        load_csv_data(session, seed_dir / 'markets.csv', DimMarket, 'market_id')
        
        # Load prices
        load_price_data(session, seed_dir / 'prices.csv', source_ids.get('FAOSTAT'))
        
        # Load forecasts
        load_forecast_data(session, seed_dir / 'forecasts.csv')
        
        session.commit()
        logger.info("Seed data loaded successfully")
        
    except Exception as e:
        session.rollback()
        logger.error(f"Error loading seed data: {e}")
        raise
    finally:
        session.close()

def load_csv_data(session, file_path, model_class, id_field):
    """Generic CSV loader for dimension tables."""
    if not file_path.exists():
        logger.warning(f"Seed file not found: {file_path}")
        return
    
    logger.info(f"Loading {model_class.__name__} from {file_path.name}")
    
    with open(file_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Convert UUID fields
            if id_field in row:
                row[id_field] = uuid.UUID(row[id_field])
            
            # Convert boolean fields
            for key, value in row.items():
                if value.lower() in ('true', 'false'):
                    row[key] = value.lower() == 'true'
                elif value == '':
                    row[key] = None
            
            obj = model_class(**row)
            session.merge(obj)

def load_price_data(session, file_path, source_id):
    """Load price data from CSV."""
    if not file_path.exists():
        return
    
    logger.info(f"Loading price data from {file_path.name}")
    
    with open(file_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            price = FactPrice(
                date=datetime.strptime(row['date'], '%Y-%m-%d'),
                commodity_id=uuid.UUID(row['commodity_id']),
                market_id=uuid.UUID(row['market_id']),
                price=float(row['price']),
                currency_code=row['currency_code'],
                unit=row['unit'],
                price_usd=float(row['price_usd']) if row.get('price_usd') else None,
                source_id=source_id,
                quality_score=1.0,
                is_outlier=False
            )
            session.add(price)

def load_forecast_data(session, file_path):
    """Load forecast data from CSV."""
    if not file_path.exists():
        return
    
    logger.info(f"Loading forecast data from {file_path.name}")
    
    with open(file_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            forecast = FactForecast(
                forecast_date=datetime.strptime(row['forecast_date'], '%Y-%m-%d'),
                target_date=datetime.strptime(row['target_date'], '%Y-%m-%d'),
                horizon_days=int(row['horizon_days']),
                commodity_id=uuid.UUID(row['commodity_id']),
                market_id=uuid.UUID(row['market_id']),
                predicted_price=float(row['predicted_price']),
                lower_bound=float(row['lower_bound']) if row.get('lower_bound') else None,
                upper_bound=float(row['upper_bound']) if row.get('upper_bound') else None,
                confidence_level=float(row['confidence_level']) if row.get('confidence_level') else 0.95,
                model_name=row['model_name'],
                backtest_mape=float(row['backtest_mape']) if row.get('backtest_mape') else None,
                backtest_rmse=float(row['backtest_rmse']) if row.get('backtest_rmse') else None
            )
            session.add(forecast)

def main():
    """Main initialization function."""
    logger.info("Starting database initialization...")
    
    try:
        # Create tables
        engine = create_database_tables()
        
        # Load seed data
        load_seed_data(engine)
        
        logger.info("Database initialization completed successfully")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()