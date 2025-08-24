import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

// Create axios instance with base configuration
export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// API response interfaces
export interface ApiResponse<T> {
  items?: T[];
  total?: number;
  page?: number;
  size?: number;
  pages?: number;
  has_next?: boolean;
  has_prev?: boolean;
  data?: T;
  success?: boolean;
  message?: string;
}

export interface Commodity {
  commodity_id: string;
  name: string;
  category: string;
  grade?: string;
  hs_code?: string;
  description?: string;
  unit_of_measure: string;
  market_count?: number;
  price_points?: number;
  latest_price?: number;
  price_currency?: string;
  created_at: string;
  updated_at: string;
}

export interface Market {
  market_id: string;
  country: string;
  admin1?: string;
  admin2?: string;
  market_name: string;
  market_type: string;
  latitude?: number;
  longitude?: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface Price {
  id: string;
  date: string;
  commodity_id: string;
  market_id: string;
  price: number;
  currency_code: string;
  unit: string;
  price_usd?: number;
  source_id: string;
  quality_score: number;
  is_outlier: boolean;
  created_at: string;
}

export interface Forecast {
  id: string;
  forecast_date: string;
  target_date: string;
  horizon_days: number;
  commodity_id: string;
  market_id: string;
  predicted_price: number;
  lower_bound?: number;
  upper_bound?: number;
  confidence_level: number;
  model_name: string;
  model_version?: string;
  backtest_mape?: number;
  backtest_rmse?: number;
  created_at: string;
}

export interface Dataset {
  dataset_id: string;
  name: string;
  description: string;
  category: string;
  source_id: string;
  table_name: string;
  file_format: string;
  file_size_mb: number;
  record_count: number;
  date_range_start: string;
  date_range_end: string;
  refresh_frequency: string;
  last_refresh: string;
  next_refresh: string;
  is_active: boolean;
  tags: string[];
  schema_version: string;
  created_at: string;
  updated_at: string;
}

export interface TrendAnalysis {
  commodity_id: string;
  market_id?: string;
  period_days: number;
  min_price: number;
  max_price: number;
  avg_price: number;
  median_price: number;
  volatility: number;
  trend_direction: 'up' | 'down' | 'stable';
  trend_strength: number;
  data_points: Array<{
    date: string;
    price: number;
    volume?: number;
  }>;
}

export interface RiskAnalysis {
  commodity_id: string;
  region: string;
  risk_index: number;
  risk_level: 'low' | 'medium' | 'high' | 'critical';
  contributing_factors: {
    price_volatility: number;
    supply_tightness: number;
    weather: number;
    trade_disruption: number;
    macro_economic: number;
  };
  recommendations: string[];
}

// API functions
export const commoditiesApi = {
  getAll: (params?: {
    category?: string;
    search?: string;
    skip?: number;
    limit?: number;
  }) => api.get<ApiResponse<Commodity>>('/commodities', { params }),
  
  getById: (id: string) => api.get<Commodity>(`/commodities/${id}`),
  
  getCategories: () => api.get<string[]>('/commodities/categories/list'),
};

export const marketsApi = {
  getAll: (params?: {
    country?: string;
    market_type?: string;
    active_only?: boolean;
    skip?: number;
    limit?: number;
  }) => api.get<ApiResponse<Market>>('/markets', { params }),
  
  getById: (id: string) => api.get<Market>(`/markets/${id}`),
  
  getCountries: () => api.get<string[]>('/markets/countries/list'),
};

export const pricesApi = {
  getAll: (params?: {
    commodity_id?: string;
    market_id?: string;
    start_date?: string;
    end_date?: string;
    currency?: string;
    exclude_outliers?: boolean;
    skip?: number;
    limit?: number;
  }) => api.get<ApiResponse<Price>>('/prices', { params }),
  
  getTrends: (params: {
    commodity_id: string;
    market_id?: string;
    period_days?: number;
  }) => api.get<TrendAnalysis>('/prices/trends', { params }),
  
  getLatest: (params?: {
    commodity_id?: string;
    market_id?: string;
    limit?: number;
  }) => api.get<ApiResponse<Price>>('/prices/latest', { params }),
};

export const forecastsApi = {
  getAll: (params?: {
    commodity_id?: string;
    market_id?: string;
    horizon_days?: number;
    model_name?: string;
    min_confidence?: number;
    skip?: number;
    limit?: number;
  }) => api.get<ApiResponse<Forecast>>('/forecasts', { params }),
  
  getLatest: (params: {
    commodity_id: string;
    market_id?: string;
    horizons?: number[];
  }) => api.get<{
    commodity_id: string;
    forecasts: Forecast[];
  }>('/forecasts/latest', { params }),
  
  getPerformance: (params?: {
    model_name?: string;
    commodity_id?: string;
  }) => api.get('/forecasts/performance', { params }),
};

export const datasetsApi = {
  getAll: (params?: {
    category?: string;
    source_id?: string;
    is_active?: boolean;
    search?: string;
    skip?: number;
    limit?: number;
  }) => api.get<ApiResponse<Dataset>>('/datasets', { params }),
  
  getById: (id: string) => api.get<Dataset>(`/datasets/${id}`),
  
  getQualitySummary: () => api.get('/datasets/quality-summary'),
};

export const analyticsApi = {
  getSummary: () => api.get('/analytics/summary'),
  
  getRiskDashboard: (params?: {
    region?: string;
    commodity_id?: string;
    risk_threshold?: number;
  }) => api.get<RiskAnalysis[]>('/analytics/risk-dashboard', { params }),
  
  getMarketIntelligence: (params: {
    commodity_id: string;
    period_days?: number;
  }) => api.get('/analytics/market-intelligence', { params }),
};

// Health check
export const healthApi = {
  check: () => api.get('/health'),
};