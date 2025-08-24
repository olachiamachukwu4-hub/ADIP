'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { 
  Search, 
  Download, 
  Database,
  FileText,
  Tag,
  RefreshCw,
  Eye,
  CheckCircle,
  AlertCircle,
  Clock
} from 'lucide-react';
import { Card } from '@/components/ui/Card';
import { LoadingSkeleton } from '@/components/ui/Loading';
import { Dataset } from '@/lib/api';
import toast from 'react-hot-toast';

interface FilterState {
  search: string;
  category: string;
  source: string;
  isActive: boolean | null;
}

const categories = [
  'All Categories',
  'prices',
  'production', 
  'trade',
  'weather',
  'markets'
];

const sources = [
  'All Sources',
  'FAOSTAT',
  'World Bank',
  'National Agencies',
  'Weather APIs'
];

export default function DataCatalogPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [filteredDatasets, setFilteredDatasets] = useState<Dataset[]>([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState<FilterState>({
    search: '',
    category: 'All Categories',
    source: 'All Sources',
    isActive: null
  });
  const [totalCount, setTotalCount] = useState(0);

  const fetchDatasets = async () => {
    try {
      setLoading(true);
      
      // Mock data for demonstration
      const mockDatasets: Dataset[] = [
        {
          dataset_id: '1',
          name: 'Global Commodity Prices',
          description: 'Daily commodity prices from major global markets including cereals, oilseeds, and cash crops',
          category: 'prices',
          source_id: 'worldbank',
          table_name: 'fact_price',
          file_format: 'csv',
          file_size_mb: 45.2,
          record_count: 125000,
          date_range_start: '2020-01-01',
          date_range_end: '2024-08-24',
          refresh_frequency: 'daily',
          last_refresh: '2024-08-24T02:15:00Z',
          next_refresh: '2024-08-25T02:15:00Z',
          is_active: true,
          tags: ['prices', 'global', 'commodities', 'daily'],
          schema_version: '1.2',
          created_at: '2024-01-01T00:00:00Z',
          updated_at: '2024-08-24T02:15:00Z'
        },
        {
          dataset_id: '2',
          name: 'African Market Prices',
          description: 'Wholesale and retail prices from African markets covering 15 countries',
          category: 'prices',
          source_id: 'national_agencies',
          table_name: 'fact_price',
          file_format: 'json',
          file_size_mb: 23.8,
          record_count: 67500,
          date_range_start: '2021-01-01',
          date_range_end: '2024-08-24',
          refresh_frequency: 'weekly',
          last_refresh: '2024-08-22T00:00:00Z',
          next_refresh: '2024-08-29T00:00:00Z',
          is_active: true,
          tags: ['prices', 'africa', 'markets', 'weekly'],
          schema_version: '1.1',
          created_at: '2024-01-15T00:00:00Z',
          updated_at: '2024-08-22T00:00:00Z'
        },
        {
          dataset_id: '3',
          name: 'Production Statistics',
          description: 'Annual production data by country and commodity from FAO',
          category: 'production',
          source_id: 'faostat',
          table_name: 'fact_production',
          file_format: 'csv',
          file_size_mb: 12.4,
          record_count: 15400,
          date_range_start: '2000-01-01',
          date_range_end: '2023-12-31',
          refresh_frequency: 'annually',
          last_refresh: '2024-03-15T00:00:00Z',
          next_refresh: '2025-03-15T00:00:00Z',
          is_active: true,
          tags: ['production', 'annual', 'fao', 'countries'],
          schema_version: '2.0',
          created_at: '2024-01-01T00:00:00Z',
          updated_at: '2024-03-15T00:00:00Z'
        },
        {
          dataset_id: '4',
          name: 'Weather Data Archive',
          description: 'Historical weather data for agricultural regions',
          category: 'weather',
          source_id: 'weather_apis',
          table_name: 'fact_weather',
          file_format: 'parquet',
          file_size_mb: 156.7,
          record_count: 2100000,
          date_range_start: '2015-01-01',
          date_range_end: '2024-08-24',
          refresh_frequency: 'daily',
          last_refresh: '2024-08-24T06:00:00Z',
          next_refresh: '2024-08-25T06:00:00Z',
          is_active: false,
          tags: ['weather', 'historical', 'regions', 'climate'],
          schema_version: '1.0',
          created_at: '2024-02-01T00:00:00Z',
          updated_at: '2024-08-24T06:00:00Z'
        },
        {
          dataset_id: '5',
          name: 'Trade Flow Data',
          description: 'International trade flows for agricultural commodities',
          category: 'trade',
          source_id: 'faostat',
          table_name: 'fact_trade',
          file_format: 'csv',
          file_size_mb: 89.3,
          record_count: 340000,
          date_range_start: '2010-01-01',
          date_range_end: '2023-12-31',
          refresh_frequency: 'quarterly',
          last_refresh: '2024-07-01T00:00:00Z',
          next_refresh: '2024-10-01T00:00:00Z',
          is_active: true,
          tags: ['trade', 'international', 'quarterly', 'exports'],
          schema_version: '1.3',
          created_at: '2024-01-01T00:00:00Z',
          updated_at: '2024-07-01T00:00:00Z'
        },
        {
          dataset_id: '6',
          name: 'Market Directory',
          description: 'Comprehensive directory of agricultural markets worldwide',
          category: 'markets',
          source_id: 'national_agencies',
          table_name: 'dim_market',
          file_format: 'json',
          file_size_mb: 5.2,
          record_count: 2450,
          date_range_start: '2024-01-01',
          date_range_end: '2024-08-24',
          refresh_frequency: 'monthly',
          last_refresh: '2024-08-01T00:00:00Z',
          next_refresh: '2024-09-01T00:00:00Z',
          is_active: true,
          tags: ['markets', 'directory', 'locations', 'monthly'],
          schema_version: '1.0',
          created_at: '2024-01-01T00:00:00Z',
          updated_at: '2024-08-01T00:00:00Z'
        }
      ];
      
      setDatasets(mockDatasets);
      setTotalCount(mockDatasets.length);
      
    } catch (error) {
      console.error('Error fetching datasets:', error);
      toast.error('Failed to load datasets');
    } finally {
      setLoading(false);
    }
  };

  const applyFilters = useCallback(() => {
    let filtered = datasets;

    // Search filter
    if (filters.search) {
      filtered = filtered.filter(dataset =>
        dataset.name.toLowerCase().includes(filters.search.toLowerCase()) ||
        dataset.description.toLowerCase().includes(filters.search.toLowerCase()) ||
        dataset.tags.some(tag => tag.toLowerCase().includes(filters.search.toLowerCase()))
      );
    }

    // Category filter
    if (filters.category !== 'All Categories') {
      filtered = filtered.filter(dataset => dataset.category === filters.category);
    }

    // Source filter  
    if (filters.source !== 'All Sources') {
      filtered = filtered.filter(dataset => {
        const sourceMap: Record<string, string> = {
          'FAOSTAT': 'faostat',
          'World Bank': 'worldbank', 
          'National Agencies': 'national_agencies',
          'Weather APIs': 'weather_apis'
        };
        return dataset.source_id === sourceMap[filters.source];
      });
    }

    // Active status filter
    if (filters.isActive !== null) {
      filtered = filtered.filter(dataset => dataset.is_active === filters.isActive);
    }

    setFilteredDatasets(filtered);
  }, [datasets, filters]);

  useEffect(() => {
    fetchDatasets();
  }, []);

  useEffect(() => {
    applyFilters();
  }, [applyFilters]);

  const handleFilterChange = (key: keyof FilterState, value: string | boolean | null) => {
    setFilters(prev => ({ ...prev, [key]: value }));
  };

  const getStatusIcon = (dataset: Dataset) => {
    if (!dataset.is_active) {
      return <AlertCircle className="h-4 w-4 text-red-500" />;
    }
    
    const lastRefresh = new Date(dataset.last_refresh);
    const now = new Date();
    const hoursAgo = (now.getTime() - lastRefresh.getTime()) / (1000 * 60 * 60);
    
    if (hoursAgo < 24) {
      return <CheckCircle className="h-4 w-4 text-green-500" />;
    } else {
      return <Clock className="h-4 w-4 text-yellow-500" />;
    }
  };

  const formatFileSize = (sizeInMB: number) => {
    if (sizeInMB < 1) {
      return `${(sizeInMB * 1024).toFixed(0)} KB`;
    } else if (sizeInMB > 1024) {
      return `${(sizeInMB / 1024).toFixed(1)} GB`;
    } else {
      return `${sizeInMB.toFixed(1)} MB`;
    }
  };

  const formatNumber = (num: number) => {
    if (num >= 1000000) {
      return `${(num / 1000000).toFixed(1)}M`;
    } else if (num >= 1000) {
      return `${(num / 1000).toFixed(1)}K`;
    } else {
      return num.toString();
    }
  };

  const handleDownload = (dataset: Dataset) => {
    toast.success(`Downloading ${dataset.name}...`);
    // In a real app, this would trigger the actual download
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <LoadingSkeleton className="h-8 w-64 mb-4" />
          <LoadingSkeleton className="h-4 w-96 mb-8" />
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="bg-white rounded-lg shadow p-6 space-y-4">
                <LoadingSkeleton className="h-6 w-3/4" />
                <LoadingSkeleton className="h-4 w-full" />
                <LoadingSkeleton className="h-4 w-2/3" />
                <LoadingSkeleton className="h-8 w-20" />
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Data Catalog</h1>
          <p className="text-gray-600 mt-2">
            Browse and explore available agricultural datasets
          </p>
        </div>

        {/* Filters */}
        <Card className="mb-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {/* Search */}
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
              <input
                type="text"
                placeholder="Search datasets..."
                value={filters.search}
                onChange={(e) => handleFilterChange('search', e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            {/* Category Filter */}
            <select
              value={filters.category}
              onChange={(e) => handleFilterChange('category', e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              {categories.map(category => (
                <option key={category} value={category}>{category}</option>
              ))}
            </select>

            {/* Source Filter */}
            <select
              value={filters.source}
              onChange={(e) => handleFilterChange('source', e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              {sources.map(source => (
                <option key={source} value={source}>{source}</option>
              ))}
            </select>

            {/* Status Filter */}
            <select
              value={filters.isActive === null ? 'all' : filters.isActive ? 'active' : 'inactive'}
              onChange={(e) => {
                const value = e.target.value === 'all' ? null : e.target.value === 'active';
                handleFilterChange('isActive', value);
              }}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="all">All Status</option>
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
            </select>
          </div>
        </Card>

        {/* Results Summary */}
        <div className="flex items-center justify-between mb-6">
          <p className="text-gray-600">
            Showing {filteredDatasets.length} of {totalCount} datasets
          </p>
          <button
            onClick={fetchDatasets}
            className="flex items-center px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
          >
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </button>
        </div>

        {/* Dataset Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredDatasets.map((dataset) => (
            <Card key={dataset.dataset_id} className="hover:shadow-lg transition-shadow duration-200" hover>
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center">
                  <Database className="h-6 w-6 text-blue-600 mr-2" />
                  <div>
                    <h3 className="font-bold text-gray-900">{dataset.name}</h3>
                    <p className="text-sm text-gray-500 capitalize">{dataset.category}</p>
                  </div>
                </div>
                {getStatusIcon(dataset)}
              </div>

              <p className="text-gray-600 text-sm mb-4 line-clamp-3">
                {dataset.description}
              </p>

              {/* Dataset Metadata */}
              <div className="space-y-2 mb-4">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-500">Records:</span>
                  <span className="font-medium">{formatNumber(dataset.record_count)}</span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-500">Size:</span>
                  <span className="font-medium">{formatFileSize(dataset.file_size_mb)}</span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-500">Format:</span>
                  <span className="font-medium uppercase">{dataset.file_format}</span>
                </div>
                <div className="flex items-center justify-between text-sm">
                  <span className="text-gray-500">Updated:</span>
                  <span className="font-medium capitalize">{dataset.refresh_frequency}</span>
                </div>
              </div>

              {/* Tags */}
              <div className="flex flex-wrap gap-1 mb-4">
                {dataset.tags.slice(0, 3).map((tag, index) => (
                  <span
                    key={index}
                    className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800"
                  >
                    <Tag className="h-3 w-3 mr-1" />
                    {tag}
                  </span>
                ))}
                {dataset.tags.length > 3 && (
                  <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
                    +{dataset.tags.length - 3} more
                  </span>
                )}
              </div>

              {/* Actions */}
              <div className="flex items-center justify-between pt-4 border-t border-gray-200">
                <button
                  onClick={() => handleDownload(dataset)}
                  className="flex items-center px-3 py-2 text-sm font-medium text-blue-600 hover:text-blue-800"
                >
                  <Download className="h-4 w-4 mr-1" />
                  Download
                </button>
                <button className="flex items-center px-3 py-2 text-sm font-medium text-gray-600 hover:text-gray-800">
                  <Eye className="h-4 w-4 mr-1" />
                  Preview
                </button>
                <button className="flex items-center px-3 py-2 text-sm font-medium text-gray-600 hover:text-gray-800">
                  <FileText className="h-4 w-4 mr-1" />
                  Schema
                </button>
              </div>
            </Card>
          ))}
        </div>

        {/* Empty State */}
        {filteredDatasets.length === 0 && !loading && (
          <div className="text-center py-12">
            <Database className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No datasets found</h3>
            <p className="text-gray-600 mb-4">Try adjusting your filters or search terms.</p>
            <button
              onClick={() => setFilters({
                search: '',
                category: 'All Categories',
                source: 'All Sources',
                isActive: null
              })}
              className="text-blue-600 hover:text-blue-800 font-medium"
            >
              Clear all filters
            </button>
          </div>
        )}
      </div>
    </div>
  );
}