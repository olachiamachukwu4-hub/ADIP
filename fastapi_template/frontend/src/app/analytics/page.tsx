'use client';

import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  TrendingUp,
  MapPin,
  AlertTriangle,
  Target,
  Calendar,
  Filter,
  Download,
  RefreshCw,
  Globe,
  Users,
  Activity
} from 'lucide-react';
import { Card, StatCard, ChartCard } from '@/components/ui/Card';
import { Loading } from '@/components/ui/Loading';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  ScatterChart,
  Scatter
} from 'recharts';
import toast from 'react-hot-toast';

interface AnalyticsData {
  marketSummary: {
    totalVolume: number;
    avgPrice: number;
    priceChange: number;
    marketCount: number;
  };
  priceVolatility: Array<{
    commodity: string;
    volatility: number;
    avgPrice: number;
  }>;
  regionalPrices: Array<{
    region: string;
    maize: number;
    rice: number;
    wheat: number;
  }>;
  seasonalTrends: Array<{
    month: string;
    production: number;
    prices: number;
  }>;
  riskMetrics: Array<{
    name: string;
    value: number;
    color: string;
  }>;
}



const mockAnalyticsData: AnalyticsData = {
  marketSummary: {
    totalVolume: 2400000,
    avgPrice: 0.42,
    priceChange: 3.2,
    marketCount: 150
  },
  priceVolatility: [
    { commodity: 'Maize', volatility: 12.5, avgPrice: 0.28 },
    { commodity: 'Rice', volatility: 8.7, avgPrice: 0.85 },
    { commodity: 'Wheat', volatility: 15.2, avgPrice: 0.35 },
    { commodity: 'Sorghum', volatility: 18.9, avgPrice: 0.22 },
    { commodity: 'Millet', volatility: 22.1, avgPrice: 0.31 }
  ],
  regionalPrices: [
    { region: 'West Africa', maize: 0.29, rice: 0.87, wheat: 0.36 },
    { region: 'East Africa', maize: 0.31, rice: 0.82, wheat: 0.38 },
    { region: 'Southern Africa', maize: 0.25, rice: 0.89, wheat: 0.33 },
    { region: 'Central Africa', maize: 0.33, rice: 0.85, wheat: 0.40 }
  ],
  seasonalTrends: [
    { month: 'Jan', production: 85, prices: 0.32 },
    { month: 'Feb', production: 78, prices: 0.34 },
    { month: 'Mar', production: 92, prices: 0.31 },
    { month: 'Apr', production: 108, prices: 0.28 },
    { month: 'May', production: 125, prices: 0.25 },
    { month: 'Jun', production: 142, prices: 0.22 },
    { month: 'Jul', production: 168, prices: 0.20 },
    { month: 'Aug', production: 155, prices: 0.23 },
    { month: 'Sep', production: 135, prices: 0.26 },
    { month: 'Oct', production: 118, prices: 0.29 },
    { month: 'Nov', production: 95, prices: 0.33 },
    { month: 'Dec', production: 88, prices: 0.35 }
  ],
  riskMetrics: [
    { name: 'Price Volatility', value: 30, color: '#EF4444' },
    { name: 'Supply Risk', value: 25, color: '#F59E0B' },
    { name: 'Weather Risk', value: 20, color: '#3B82F6' },
    { name: 'Trade Risk', value: 15, color: '#10B981' },
    { name: 'Other', value: 10, color: '#8B5CF6' }
  ]
};

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [selectedTimeframe, setSelectedTimeframe] = useState('30d');
  const [selectedRegion, setSelectedRegion] = useState('All Regions');

  useEffect(() => {
    fetchAnalyticsData();
  }, [selectedTimeframe, selectedRegion]);

  const fetchAnalyticsData = async () => {
    try {
      setLoading(true);
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 1000));
      setData(mockAnalyticsData);
    } catch (error) {
      console.error('Error fetching analytics data:', error);
      toast.error('Failed to load analytics data');
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    await fetchAnalyticsData();
    toast.success('Analytics data refreshed');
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

  if (loading && !data) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loading size="lg" text="Loading analytics..." />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Market Analytics</h1>
              <p className="text-gray-600 mt-2">
                Comprehensive market intelligence and trend analysis
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <select
                value={selectedTimeframe}
                onChange={(e) => setSelectedTimeframe(e.target.value)}
                className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="7d">Last 7 days</option>
                <option value="30d">Last 30 days</option>
                <option value="90d">Last 90 days</option>
                <option value="1y">Last year</option>
              </select>
              <select
                value={selectedRegion}
                onChange={(e) => setSelectedRegion(e.target.value)}
                className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                <option value="All Regions">All Regions</option>
                <option value="West Africa">West Africa</option>
                <option value="East Africa">East Africa</option>
                <option value="Southern Africa">Southern Africa</option>
              </select>
              <button
                onClick={handleRefresh}
                className="flex items-center px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50"
              >
                <RefreshCw className="h-4 w-4 mr-2" />
                Refresh
              </button>
            </div>
          </div>
        </div>

        {/* Key Metrics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatCard
            title="Total Volume"
            value={formatNumber(data?.marketSummary.totalVolume || 0) + ' MT'}
            change={{
              value: '+12.3%',
              type: 'increase'
            }}
            icon={<BarChart3 className="h-6 w-6" />}
            description="Monthly trading volume"
          />
          <StatCard
            title="Average Price"
            value={`$${data?.marketSummary.avgPrice?.toFixed(2) || '0.00'}`}
            change={{
              value: `${(data?.marketSummary.priceChange || 0) > 0 ? '+' : ''}${data?.marketSummary.priceChange || 0}%`,
              type: (data?.marketSummary.priceChange || 0) > 0 ? 'increase' : 'decrease'
            }}
            icon={<TrendingUp className="h-6 w-6" />}
            description="Weighted average per kg"
          />
          <StatCard
            title="Active Markets"
            value={data?.marketSummary.marketCount || 0}
            icon={<MapPin className="h-6 w-6" />}
            description="Reporting markets"
          />
          <StatCard
            title="Price Volatility"
            value="14.2%"
            change={{
              value: '-2.1%',
              type: 'decrease'
            }}
            icon={<Activity className="h-6 w-6" />}
            description="30-day volatility"
          />
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          {/* Price Volatility Chart */}
          <ChartCard title="Price Volatility by Commodity" height="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart data={data?.priceVolatility || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="avgPrice" 
                  type="number"
                  domain={['dataMin', 'dataMax']}
                  tickFormatter={(value) => `$${value.toFixed(2)}`}
                  name="Average Price"
                />
                <YAxis 
                  dataKey="volatility" 
                  type="number"
                  tickFormatter={(value) => `${value}%`}
                  name="Volatility"
                />
                <Tooltip 
                  formatter={(value, name) => [
                    name === 'volatility' ? `${value}%` : `$${typeof value === 'number' ? value.toFixed(2) : value}`,
                    name === 'volatility' ? 'Volatility' : 'Average Price'
                  ]}
                  labelFormatter={(label, payload) => 
                    payload?.[0]?.payload?.commodity || ''
                  }
                />
                <Scatter dataKey="volatility" fill="#3B82F6" />
              </ScatterChart>
            </ResponsiveContainer>
          </ChartCard>

          {/* Regional Prices */}
          <ChartCard title="Regional Price Comparison" height="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.regionalPrices || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="region" />
                <YAxis tickFormatter={(value) => `$${value.toFixed(2)}`} />
                <Tooltip formatter={(value: number) => `$${value.toFixed(2)}/kg`} />
                <Legend />
                <Bar dataKey="maize" fill="#3B82F6" name="Maize" />
                <Bar dataKey="rice" fill="#10B981" name="Rice" />
                <Bar dataKey="wheat" fill="#F59E0B" name="Wheat" />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>

          {/* Seasonal Trends */}
          <ChartCard title="Seasonal Production vs Prices" height="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data?.seasonalTrends || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis yAxisId="left" orientation="left" />
                <YAxis yAxisId="right" orientation="right" />
                <Tooltip />
                <Legend />
                <Bar 
                  yAxisId="left" 
                  dataKey="production" 
                  fill="#10B981" 
                  name="Production Index"
                  opacity={0.7}
                />
                <Line 
                  yAxisId="right"
                  type="monotone" 
                  dataKey="prices" 
                  stroke="#EF4444" 
                  strokeWidth={3}
                  name="Average Price ($)"
                />
              </LineChart>
            </ResponsiveContainer>
          </ChartCard>

          {/* Risk Metrics */}
          <ChartCard title="Risk Factor Distribution" height="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data?.riskMetrics || []}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  outerRadius={100}
                  fill="#8884d8"
                  label={({ name, percent }) => `${name} ${((percent || 0) * 100).toFixed(0)}%`}
                >
                  {data?.riskMetrics.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => `${value}%`} />
              </PieChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        {/* Market Intelligence Panel */}
        <Card title="Market Intelligence" className="mb-8">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div className="p-4 bg-blue-50 rounded-lg">
              <div className="flex items-center mb-3">
                <TrendingUp className="h-6 w-6 text-blue-600 mr-2" />
                <h4 className="font-semibold text-gray-900">Price Trends</h4>
              </div>
              <p className="text-sm text-gray-600 mb-2">
                Maize prices showing upward momentum with 3.2% increase this month.
              </p>
              <p className="text-xs text-blue-600 font-medium">Confidence: High</p>
            </div>

            <div className="p-4 bg-yellow-50 rounded-lg">
              <div className="flex items-center mb-3">
                <AlertTriangle className="h-6 w-6 text-yellow-600 mr-2" />
                <h4 className="font-semibold text-gray-900">Risk Alert</h4>
              </div>
              <p className="text-sm text-gray-600 mb-2">
                Weather conditions in East Africa may impact upcoming harvest.
              </p>
              <p className="text-xs text-yellow-600 font-medium">Risk Level: Medium</p>
            </div>

            <div className="p-4 bg-green-50 rounded-lg">
              <div className="flex items-center mb-3">
                <Target className="h-6 w-6 text-green-600 mr-2" />
                <h4 className="font-semibold text-gray-900">Opportunities</h4>
              </div>
              <p className="text-sm text-gray-600 mb-2">
                Rice prices stable with potential for increased trade volumes.
              </p>
              <p className="text-xs text-green-600 font-medium">Impact: Positive</p>
            </div>
          </div>
        </Card>

        {/* Export Options */}
        <Card title="Export & Reports">
          <div className="flex flex-wrap gap-4">
            <button className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
              <Download className="h-4 w-4 mr-2" />
              Download PDF Report
            </button>
            <button className="flex items-center px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors">
              <Download className="h-4 w-4 mr-2" />
              Export to Excel
            </button>
            <button className="flex items-center px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors">
              <Download className="h-4 w-4 mr-2" />
              API Data Export
            </button>
          </div>
        </Card>
      </div>
    </div>
  );
}