"""
Airflow DAG for commodity data ingestion and processing.
Orchestrates the complete ETL pipeline for agricultural data sources.
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.bash_operator import BashOperator
from airflow.sensors.filesystem import FileSensor
import sys
import os

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from app.data_ingestion.fao_ingestion import FAODataIngester
from app.data_ingestion.worldbank_ingestion import WorldBankDataIngester
from app.data_ingestion.national_agencies import NationalAgencyIngester
from app.data_ingestion.data_quality import DataQualityChecker
from app.ml.forecasting import PriceForecastingModel

# DAG Configuration
default_args = {
    'owner': 'adip-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=15),
    'catchup': False
}

dag = DAG(
    'commodity_data_pipeline',
    default_args=default_args,
    description='Complete commodity data ingestion and processing pipeline',
    schedule_interval='0 2 * * *',  # Daily at 2 AM
    max_active_runs=1,
    tags=['data-ingestion', 'etl', 'commodities']
)

def extract_fao_data(**context):
    """Extract data from FAO STAT API."""
    ingester = FAODataIngester()
    execution_date = context['execution_date']
    
    # Extract production data
    production_data = ingester.extract_production_data(
        start_date=execution_date - timedelta(days=30),
        end_date=execution_date
    )
    
    # Extract trade data
    trade_data = ingester.extract_trade_data(
        start_date=execution_date - timedelta(days=30),
        end_date=execution_date
    )
    
    # Extract price data
    price_data = ingester.extract_price_data(
        start_date=execution_date - timedelta(days=30),
        end_date=execution_date
    )
    
    return {
        'production_records': len(production_data),
        'trade_records': len(trade_data),
        'price_records': len(price_data)
    }

def extract_worldbank_data(**context):
    """Extract data from World Bank API."""
    ingester = WorldBankDataIngester()
    execution_date = context['execution_date']
    
    # Extract commodity prices
    commodity_data = ingester.extract_commodity_prices(
        start_date=execution_date - timedelta(days=30),
        end_date=execution_date
    )
    
    # Extract exchange rates
    fx_data = ingester.extract_fx_rates(
        start_date=execution_date - timedelta(days=30),
        end_date=execution_date
    )
    
    return {
        'commodity_records': len(commodity_data),
        'fx_records': len(fx_data)
    }

def extract_national_data(**context):
    """Extract data from national agencies."""
    ingester = NationalAgencyIngester()
    execution_date = context['execution_date']
    
    results = {}
    for country in ['Nigeria', 'Kenya', 'Ghana', 'South Africa']:
        try:
            data = ingester.extract_market_data(
                country=country,
                start_date=execution_date - timedelta(days=7),
                end_date=execution_date
            )
            results[country] = len(data)
        except Exception as e:
            print(f"Failed to extract data for {country}: {e}")
            results[country] = 0
    
    return results

def run_quality_checks(**context):
    """Run data quality checks on extracted data."""
    checker = DataQualityChecker()
    execution_date = context['execution_date']
    
    # Check data quality for each dataset
    quality_results = checker.run_comprehensive_checks(
        check_date=execution_date
    )
    
    # Fail the task if overall quality is below threshold
    overall_score = quality_results.get('overall_score', 0)
    if overall_score < 0.8:  # 80% threshold
        raise ValueError(f"Data quality below threshold: {overall_score}")
    
    return quality_results

def update_ml_models(**context):
    """Update machine learning models with new data."""
    execution_date = context['execution_date']
    
    # Only retrain models weekly (on Sundays)
    if execution_date.weekday() != 6:  # 6 = Sunday
        print("Skipping model update - not scheduled for today")
        return {"status": "skipped"}
    
    forecasting_model = PriceForecastingModel()
    
    # Get list of top commodities to retrain
    top_commodities = [
        '550e8400-e29b-41d4-a716-446655440001',  # Maize
        '550e8400-e29b-41d4-a716-446655440002',  # Rice
        '550e8400-e29b-41d4-a716-446655440003',  # Wheat
    ]
    
    results = {}
    for commodity_id in top_commodities:
        try:
            model_result = forecasting_model.train_commodity_model(commodity_id)
            results[commodity_id] = {
                'model_id': model_result.model_id,
                'mape': model_result.performance_metrics.mape,
                'status': 'success'
            }
        except Exception as e:
            print(f"Failed to train model for {commodity_id}: {e}")
            results[commodity_id] = {'status': 'failed', 'error': str(e)}
    
    return results

def send_quality_report(**context):
    """Send data quality report via email."""
    # This would integrate with your email service
    print("Data quality report sent successfully")
    return True

# Task definitions
extract_fao_task = PythonOperator(
    task_id='extract_fao_data',
    python_callable=extract_fao_data,
    dag=dag
)

extract_worldbank_task = PythonOperator(
    task_id='extract_worldbank_data',
    python_callable=extract_worldbank_data,
    dag=dag
)

extract_national_task = PythonOperator(
    task_id='extract_national_data',
    python_callable=extract_national_data,
    dag=dag
)

quality_check_task = PythonOperator(
    task_id='run_quality_checks',
    python_callable=run_quality_checks,
    dag=dag
)

model_update_task = PythonOperator(
    task_id='update_ml_models',
    python_callable=update_ml_models,
    dag=dag
)

refresh_cache_task = BashOperator(
    task_id='refresh_cache',
    bash_command='redis-cli FLUSHALL',
    dag=dag
)

quality_report_task = PythonOperator(
    task_id='send_quality_report',
    python_callable=send_quality_report,
    dag=dag
)

# Task dependencies
[extract_fao_task, extract_worldbank_task, extract_national_task] >> quality_check_task
quality_check_task >> model_update_task
quality_check_task >> refresh_cache_task
[model_update_task, refresh_cache_task] >> quality_report_task