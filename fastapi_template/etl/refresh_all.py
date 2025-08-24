#!/usr/bin/env python3
"""
Main ETL refresh script for Agro-Processing Data Insights Portal
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add app to path
sys.path.append(str(Path(__file__).parent.parent))

from app.data_ingestion.data_pipeline import DataIngestionPipeline

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('etl_refresh.log')
    ]
)

logger = logging.getLogger(__name__)

async def main():
    """Main ETL refresh function."""
    
    logger.info("Starting ETL refresh process")
    
    try:
        # Initialize pipeline
        pipeline = DataIngestionPipeline()
        
        # Run full pipeline
        results = await pipeline.run_full_pipeline()
        
        # Log results
        logger.info(f"ETL completed successfully:")
        logger.info(f"- Duration: {results['duration_minutes']:.2f} minutes")
        logger.info(f"- Records processed: {results['summary']['total_records']}")
        logger.info(f"- Successful sources: {results['summary']['successful_sources']}")
        logger.info(f"- Failed sources: {results['summary']['failed_sources']}")
        logger.info(f"- Quality issues: {results['summary']['quality_issues']}")
        
        return 0
        
    except Exception as e:
        logger.error(f"ETL refresh failed: {str(e)}")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)