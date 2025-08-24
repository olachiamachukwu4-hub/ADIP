'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { 
  TrendingUp, 
  MapPin, 
  Target, 
  AlertTriangle, 
  BarChart3,
  RefreshCw,
  Calendar,
  Filter,
  Download,
  ExternalLink
} from 'lucide-react';
import { Card, StatCard, ChartCard } from '@/components/ui/Card';
import { Loading } from '@/components/ui/Loading';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import toast from 'react-hot-toast';

interface DashboardData {
  summary: {
    total_commodities: number;
    active_markets: number;
    latest_prices: number;
    forecast_accuracy: number;
  };
  recent_prices: Array<{
    date: string;
    maize: number;
    rice: number;
    wheat: number;
  }>;
  risk_alerts: Array<{
    commodity: string;
    region: string;
    risk_level: 'high' | 'medium' | 'low';
    message: string;
  }>;
}

const dashboardCards = [
  {
    title: 'Commodity Trends',
    description: 'Price and volume time series with YoY comparisons',
    icon: TrendingUp,
    href: '/dashboard/trends',
    color: 'blue',
    status: 'Available'
  },
  {
    title: 'Price Heatmaps', 
    description: 'Regional price comparisons and geographic analysis',
    icon: MapPin,
    href: '/dashboard/heatmaps',
    color: 'green',
    status: 'Available'
  },
  {
    title: 'Price Forecasts',
    description: '30/90/180-day predictions with confidence intervals', 
    icon: Target,
    href: '/dashboard/forecasts',
    color: 'purple',
    status: 'Available'
  },
  {
    title: 'Risk Analysis',
    description: 'Supply chain risk assessment and alerts',
    icon: AlertTriangle,
    href: '/dashboard/risk',
    color: 'red', 
    status: 'Available'
  }
];

const mockData = {
  summary: {
    total_commodities: 25,
    active_markets: 150,
    latest_prices: 1247,
    forecast_accuracy: 87.3
  },
  recent_prices: [
    { date: '2024-08-01', maize: 0.26, rice: 0.82, wheat: 0.34 },
    { date: '2024-08-08', maize: 0.27, rice: 0.84, wheat: 0.35 },
    { date: '2024-08-15', maize: 0.28, rice: 0.86, wheat: 0.36 },
    { date: '2024-08-22', maize: 0.29, rice: 0.85, wheat: 0.35 },
    { date: '2024-08-24', maize: 0.28, rice: 0.85, wheat: 0.35 }
  ],
  risk_alerts: [
    {
      commodity: 'Maize',
      region: 'East Africa',
      risk_level: 'high' as const,
      message: 'Weather conditions may impact yield'
    },
    {
      commodity: 'Rice',
      region: 'West Africa',
      risk_level: 'medium' as const,
      message: 'Price volatility increasing'
    }
  ]
};

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        // In a real app, this would fetch from the analytics API
        // const response = await analyticsApi.getSummary();
        
        // Simulate API call
        await new Promise(resolve => setTimeout(resolve, 1000));
        setData(mockData);
        setLastUpdated(new Date());
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
        toast.error('Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  const handleRefresh = async () => {
    setLoading(true);
    await new Promise(resolve => setTimeout(resolve, 1000));
    setLastUpdated(new Date());
    setLoading(false);
    toast.success('Dashboard refreshed');
  };

  if (loading && !data) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loading size="lg" text="Loading dashboard..." />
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
              <h1 className="text-3xl font-bold text-gray-900">Analytics Dashboard</h1>
              <p className="text-gray-600 mt-2">
                Comprehensive agricultural market intelligence and insights
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <div className="text-sm text-gray-500">
                Last updated: {lastUpdated.toLocaleString()}
              </div>
              <button
                onClick={handleRefresh}
                disabled={loading}
                className="flex items-center px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50"
              >
                <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
                Refresh
              </button>
            </div>
          </div>
        </div>

        {/* Summary Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <StatCard
            title="Total Commodities"
            value={data?.summary.total_commodities || 0}
            icon={<BarChart3 className="h-6 w-6" />}
            description="Tracked commodities"
          />
          <StatCard
            title="Active Markets"
            value={data?.summary.active_markets || 0}
            icon={<MapPin className="h-6 w-6" />}
            description="Global market locations"
          />
          <StatCard
            title="Latest Prices"
            value={data?.summary.latest_prices || 0}
            icon={<TrendingUp className="h-6 w-6" />}
            description="Price data points today"
          />
          <StatCard
            title="Forecast Accuracy"
            value={`${data?.summary.forecast_accuracy || 0}%`}
            icon={<Target className="h-6 w-6" />}
            description="30-day MAPE performance"
          />
        </div>

        {/* Dashboard Cards */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          {dashboardCards.map((card, index) => {
            const Icon = card.icon;
            const colorClasses = {
              blue: 'text-blue-600 bg-blue-100 hover:bg-blue-600',
              green: 'text-green-600 bg-green-100 hover:bg-green-600',
              purple: 'text-purple-600 bg-purple-100 hover:bg-purple-600',
              red: 'text-red-600 bg-red-100 hover:bg-red-600'
            };

            return (
              <Card key={index} className="hover:shadow-lg transition-shadow duration-200" hover>
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center">
                    <div className={`p-3 rounded-lg ${colorClasses[card.color as keyof typeof colorClasses]}`}>
                      <Icon className="h-6 w-6 text-white" />
                    </div>
                    <div className="ml-4">
                      <h3 className="text-lg font-bold text-gray-900">{card.title}</h3>
                      <p className="text-sm text-gray-600">{card.description}</p>
                    </div>
                  </div>
                  <span className="text-xs text-green-600 bg-green-100 px-2 py-1 rounded-full">
                    {card.status}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <div className="bg-gray-100 rounded-lg p-4 flex-1 mr-4">
                    <div className="text-center text-gray-500">
                      <BarChart3 className="h-8 w-8 mx-auto mb-2" />
                      <p className="text-sm">Interactive Dashboard</p>
                    </div>
                  </div>
                  <Link
                    href={card.href}
                    className={`px-4 py-2 rounded-lg font-medium text-white transition-colors duration-200 ${
                      card.color === 'blue' ? 'bg-blue-600 hover:bg-blue-700' :
                      card.color === 'green' ? 'bg-green-600 hover:bg-green-700' :
                      card.color === 'purple' ? 'bg-purple-600 hover:bg-purple-700' :
                      'bg-red-600 hover:bg-red-700'
                    }`}
                  >
                    View Dashboard
                  </Link>
                </div>
              </Card>
            );
          })}
        </div>

        {/* Recent Price Trends */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          <ChartCard title="Recent Price Trends" height="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data?.recent_prices || []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="date" 
                  tickFormatter={(value) => new Date(value).toLocaleDateString()}
                />
                <YAxis 
                  tickFormatter={(value) => `$${value.toFixed(2)}`}
                />
                <Tooltip 
                  labelFormatter={(value) => new Date(value).toLocaleDateString()}
                  formatter={(value: number, name) => [`$${value.toFixed(2)}/kg`, typeof name === 'string' ? name.charAt(0).toUpperCase() + name.slice(1) : String(name)]}
                />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="maize" 
                  stroke="#3B82F6" 
                  strokeWidth={2}
                  name="Maize"
                />
                <Line 
                  type="monotone" 
                  dataKey="rice" 
                  stroke="#10B981" 
                  strokeWidth={2}
                  name="Rice"
                />
                <Line 
                  type="monotone" 
                  dataKey="wheat" 
                  stroke="#8B5CF6" 
                  strokeWidth={2}
                  name="Wheat"
                />
              </LineChart>
            </ResponsiveContainer>
          </ChartCard>

          {/* Risk Alerts */}
          <Card title="Risk Alerts" description="Supply chain risk monitoring">
            <div className="space-y-4">
              {data?.risk_alerts.map((alert, index) => (
                <div 
                  key={index}
                  className={`p-4 rounded-lg border-l-4 ${
                    alert.risk_level === 'high' ? 'bg-red-50 border-red-400' :
                    alert.risk_level === 'medium' ? 'bg-yellow-50 border-yellow-400' :
                    'bg-green-50 border-green-400'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <h4 className="font-semibold text-gray-900">
                        {alert.commodity} - {alert.region}
                      </h4>
                      <p className="text-sm text-gray-600 mt-1">{alert.message}</p>
                    </div>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      alert.risk_level === 'high' ? 'bg-red-100 text-red-800' :
                      alert.risk_level === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-green-100 text-green-800'
                    }`}>
                      {alert.risk_level.toUpperCase()}
                    </span>
                  </div>
                </div>
              ))}
              <Link 
                href="/dashboard/risk"
                className="block w-full text-center text-blue-600 hover:text-blue-800 text-sm font-medium mt-4"
              >
                View Full Risk Analysis →
              </Link>
            </div>
          </Card>
        </div>

        {/* Quick Actions */}
        <Card title="Quick Actions" className="mb-8">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Link
              href="/data-catalog"
              className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200"
            >
              <BarChart3 className="h-8 w-8 text-blue-600 mr-3" />
              <div>
                <h4 className="font-medium text-gray-900">Browse Data Catalog</h4>
                <p className="text-sm text-gray-600">Explore available datasets</p>
              </div>
            </Link>
            <Link
              href="/downloads"
              className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200"
            >
              <Download className="h-8 w-8 text-green-600 mr-3" />
              <div>
                <h4 className="font-medium text-gray-900">Download Reports</h4>
                <p className="text-sm text-gray-600">Export data and analysis</p>
              </div>
            </Link>
            <a
              href="/api/docs"
              className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors duration-200"
            >
              <ExternalLink className="h-8 w-8 text-purple-600 mr-3" />
              <div>
                <h4 className="font-medium text-gray-900">API Documentation</h4>
                <p className="text-sm text-gray-600">Developer resources</p>
              </div>
            </a>
          </div>
        </Card>
      </div>
    </div>
  );
}