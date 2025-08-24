from pydantic_settings import BaseSettings
from pydantic import PostgresDsn
from typing import Optional, List
import os

class Settings(BaseSettings):
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Agro-Processing Data Insights Portal"
    
    # Database Configuration
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "agro_insights"
    POSTGRES_PORT: str = "5432"
    SQLALCHEMY_DATABASE_URI: Optional[str] = None
    
    # API Rate Limiting
    API_RATE_LIMIT: int = 1000  # requests per hour
    API_BURST_LIMIT: int = 100  # burst requests
    
    # Data Refresh Configuration
    DATA_REFRESH_INTERVAL_HOURS: int = 24
    FORECAST_RETRAIN_INTERVAL_HOURS: int = 168  # weekly
    
    # External Data Sources
    FAO_API_BASE_URL: str = "https://fenixservices.fao.org/faostat/api/v1"
    WORLD_BANK_API_BASE_URL: str = "https://api.worldbank.org/v2"
    
    # ML Configuration
    FORECAST_HORIZONS: List[int] = [30, 90, 180]  # days
    MODEL_VALIDATION_SPLIT: float = 0.2
    MAPE_THRESHOLD: float = 20.0  # Maximum acceptable MAPE
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # File Storage
    DATA_STORAGE_PATH: str = "./data"
    MODEL_STORAGE_PATH: str = "./models"
    
    # Supported Currencies and Units
    SUPPORTED_CURRENCIES: List[str] = ["USD", "EUR", "NGN", "GHS", "KES", "UGX"]
    SUPPORTED_UNITS: List[str] = ["kg", "mt", "tonnes", "cwt", "bushel"]
    
    # Power BI Configuration (optional)
    POWERBI_WORKSPACE_ID: Optional[str] = None
    POWERBI_CLIENT_ID: Optional[str] = None
    POWERBI_CLIENT_SECRET: Optional[str] = None

    class Config:
        case_sensitive = True
        env_file = ".env"
        
    def get_database_url(self) -> str:
        if self.SQLALCHEMY_DATABASE_URI:
            return self.SQLALCHEMY_DATABASE_URI
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

settings = Settings()