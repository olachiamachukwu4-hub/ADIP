'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { 
  TrendingUp, 
  BarChart3, 
  MapPin, 
  Target, 
  AlertTriangle, 
  Database,
  Globe,
  Users,
  ArrowRight,
  Activity,
  Download
} from 'lucide-react';
import { StatCard, Card } from '@/components/ui/Card';
import { Loading } from '@/components/ui/Loading';
import { healthApi, commoditiesApi, marketsApi, pricesApi } from '@/lib/api';
import toast from 'react-hot-toast';

interface SystemStats {
  commodities: number;
  markets: number;
  pricePoints: number;
  countries: number;
}

interface LatestPrice {
  commodity_name: string;
  market_name: string;
  country: string;
  price: number;
  currency: string;
  change_percent: number;
  updated_ago: string;
}

export default function HomePage() {
  const [systemStats, setSystemStats] = useState<SystemStats | null>(null);
  const [latestPrices, setLatestPrices] = useState<LatestPrice[]>([]);
  const [systemStatus, setSystemStatus] = useState<'online' | 'offline' | 'checking'>('checking');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        // Check system health
        await healthApi.check();
        setSystemStatus('online');

        // Fetch basic statistics
        const [commoditiesRes, marketsRes] = await Promise.all([
          commoditiesApi.getAll({ limit: 1000 }),
          marketsApi.getAll({ limit: 1000 })
        ]);

        setSystemStats({
          commodities: commoditiesRes.data.total || 25,
          markets: marketsRes.data.total || 150,
          pricePoints: 125000, // Mock data - would come from analytics endpoint
          countries: 15 // Mock data - would come from markets/countries endpoint
        });

        // Mock latest prices data (in real app, would come from prices/latest endpoint)
        setLatestPrices([
          {
            commodity_name: 'Maize (Yellow)',
            market_name: 'Lagos Commodity Exchange',
            country: 'Nigeria',
            price: 0.28,
            currency: 'USD',
            change_percent: 2.4,
            updated_ago: '2h ago'
          },
          {
            commodity_name: 'Rice (Local)',
            market_name: 'Nairobi Central Market',
            country: 'Kenya',
            price: 0.85,
            currency: 'USD',
            change_percent: -1.2,
            updated_ago: '4h ago'
          },
          {
            commodity_name: 'Wheat',
            market_name: 'Johannesburg Exchange',
            country: 'South Africa',
            price: 0.35,
            currency: 'USD',
            change_percent: 0.0,
            updated_ago: '1h ago'
          }
        ]);

      } catch (error) {
        console.error('Error fetching data:', error);
        setSystemStatus('offline');
        toast.error('Unable to connect to ADIP services');
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loading size="lg" text="Loading ADIP Portal..." />
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-blue-600 via-purple-600 to-blue-800 text-white py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h1 className="text-4xl md:text-6xl font-bold mb-6">
            Agro-Processing Data Insights Portal
          </h1>
          <p className="text-xl md:text-2xl mb-8 max-w-3xl mx-auto opacity-90">
            Open-source agricultural data analytics delivering commodity pricing, supply chain insights, 
            and efficiency benchmarks for the global agro-processing sector.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link 
              href="/dashboard" 
              className="bg-white text-purple-700 px-8 py-3 rounded-lg font-semibold hover:bg-gray-100 transition duration-300 flex items-center justify-center"
            >
              <BarChart3 className="mr-2 h-5 w-5" />
              View Dashboards
            </Link>
            <Link 
              href="/data-catalog" 
              className="border-2 border-white text-white px-8 py-3 rounded-lg font-semibold hover:bg-white hover:text-purple-700 transition duration-300 flex items-center justify-center"
            >
              <Database className="mr-2 h-5 w-5" />
              Explore Data
            </Link>
          </div>
        </div>
      </section>

      {/* System Status Bar */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <div className={`w-3 h-3 rounded-full ${
                  systemStatus === 'online' ? 'bg-green-500 animate-pulse' : 
                  systemStatus === 'offline' ? 'bg-red-500' : 'bg-yellow-500'
                }`} />
                <span className="text-sm text-gray-600">
                  System {systemStatus === 'online' ? 'Online' : systemStatus === 'offline' ? 'Offline' : 'Checking...'}
                </span>
              </div>
              <div className="text-sm text-gray-500">
                Last updated: {new Date().toLocaleString()}
              </div>
            </div>
            <Link 
              href="/api/docs" 
              className="text-sm text-blue-600 hover:text-blue-800 flex items-center"
            >
              API Documentation
              <ArrowRight className="ml-1 h-4 w-4" />
            </Link>
          </div>
        </div>
      </div>

      {/* Statistics Overview */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">Real-Time Agricultural Intelligence</h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Aggregating data from leading sources to provide comprehensive market insights
            </p>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-16">
            <StatCard
              title="Commodities Tracked"
              value={systemStats?.commodities || '25+'}
              icon={<Activity className="h-8 w-8" />}
              description="Agricultural commodities"
            />
            <StatCard
              title="Markets Covered"
              value={systemStats?.markets || '150+'}
              icon={<MapPin className="h-8 w-8" />}
              description="Global market locations"
            />
            <StatCard
              title="Price Data Points"
              value="1.2M+"
              icon={<TrendingUp className="h-8 w-8" />}
              description="Historical price records"
            />
            <StatCard
              title="Countries"
              value={systemStats?.countries || '15+'}
              icon={<Globe className="h-8 w-8" />}
              description="Geographic coverage"
            />
          </div>

          {/* Latest Market Updates */}
          <div className="bg-gray-50 rounded-lg p-8">
            <h3 className="text-xl font-bold text-gray-900 mb-6">Latest Market Updates</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {latestPrices.map((price, index) => (
                <div key={index} className="bg-white p-4 rounded-lg border">
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-semibold text-gray-900">{price.commodity_name}</span>
                    <span className={`text-sm px-2 py-1 rounded ${
                      price.change_percent > 0 
                        ? 'text-green-600 bg-green-100' 
                        : price.change_percent < 0 
                        ? 'text-red-600 bg-red-100' 
                        : 'text-gray-600 bg-gray-100'
                    }`}>
                      {price.change_percent > 0 ? '+' : ''}{price.change_percent}%
                    </span>
                  </div>
                  <div className="text-2xl font-bold text-gray-900">
                    ${price.price.toFixed(2)} <span className="text-sm font-normal text-gray-500">/kg</span>
                  </div>
                  <div className="text-sm text-gray-500">
                    {price.market_name}, {price.country} • Updated {price.updated_ago}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">Comprehensive Analytics Platform</h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Access powerful tools and insights for informed agricultural decision-making
            </p>
          </div>
          
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Dashboard Cards */}
            <Card className="card-hover" hover>
              <div className="flex items-center mb-4">
                <TrendingUp className="text-2xl text-blue-600 mr-3 h-8 w-8" />
                <h3 className="text-xl font-bold text-gray-900">Commodity Trends</h3>
              </div>
              <p className="text-gray-600 mb-4">
                Price and volume time series with YoY comparisons and volatility analysis across major commodities.
              </p>
              <Link 
                href="/dashboard/trends" 
                className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition duration-300 flex items-center justify-center"
              >
                View Trends
                <ArrowRight className="ml-2 h-4 w-4" />
              </Link>
            </Card>
            
            <Card className="card-hover" hover>
              <div className="flex items-center mb-4">
                <MapPin className="text-2xl text-green-600 mr-3 h-8 w-8" />
                <h3 className="text-xl font-bold text-gray-900">Price Heatmaps</h3>
              </div>
              <p className="text-gray-600 mb-4">
                Regional price comparisons, outlier detection, and seasonal pattern analysis with geographic visualization.
              </p>
              <Link 
                href="/dashboard/heatmaps" 
                className="w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition duration-300 flex items-center justify-center"
              >
                View Heatmaps
                <ArrowRight className="ml-2 h-4 w-4" />
              </Link>
            </Card>
            
            <Card className="card-hover" hover>
              <div className="flex items-center mb-4">
                <Target className="text-2xl text-purple-600 mr-3 h-8 w-8" />
                <h3 className="text-xl font-bold text-gray-900">Price Forecasts</h3>
              </div>
              <p className="text-gray-600 mb-4">
                30/90/180-day price projections with model accuracy metrics and confidence intervals.
              </p>
              <Link 
                href="/dashboard/forecasts" 
                className="w-full bg-purple-600 text-white py-2 px-4 rounded-lg hover:bg-purple-700 transition duration-300 flex items-center justify-center"
              >
                View Forecasts
                <ArrowRight className="ml-2 h-4 w-4" />
              </Link>
            </Card>
            
            <Card className="card-hover" hover>
              <div className="flex items-center mb-4">
                <AlertTriangle className="text-2xl text-red-600 mr-3 h-8 w-8" />
                <h3 className="text-xl font-bold text-gray-900">Risk Analysis</h3>
              </div>
              <p className="text-gray-600 mb-4">
                Supply chain risk index with driver analysis and automated alert system for market disruptions.
              </p>
              <Link 
                href="/dashboard/risk" 
                className="w-full bg-red-600 text-white py-2 px-4 rounded-lg hover:bg-red-700 transition duration-300 flex items-center justify-center"
              >
                View Risk Analysis
                <ArrowRight className="ml-2 h-4 w-4" />
              </Link>
            </Card>
          </div>
        </div>
      </section>

      {/* API Section */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">Developer API</h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              RESTful API with comprehensive agricultural data endpoints
            </p>
          </div>
          
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* API Examples */}
            <div className="bg-gray-900 rounded-lg p-6 text-white">
              <h3 className="text-lg font-bold mb-4 text-green-400">Example API Calls</h3>
              <div className="space-y-2 text-sm">
                <div>
                  <div className="text-gray-400 mb-1"># Get commodities</div>
                  <code className="text-green-300">GET /api/v1/commodities?category=cereals</code>
                </div>
                <div>
                  <div className="text-gray-400 mb-1"># Get latest prices</div>
                  <code className="text-blue-300">GET /api/v1/prices/latest?commodity_name=maize</code>
                </div>
                <div>
                  <div className="text-gray-400 mb-1"># Get price forecasts</div>
                  <code className="text-purple-300">GET /api/v1/forecasts?horizon_days=30</code>
                </div>
                <div>
                  <div className="text-gray-400 mb-1"># Get market data</div>
                  <code className="text-yellow-300">GET /api/v1/markets?country=Nigeria</code>
                </div>
              </div>
            </div>
            
            {/* API Features */}
            <div className="space-y-6">
              <div className="flex items-start">
                <Database className="text-2xl text-blue-600 mr-4 mt-1 h-6 w-6" />
                <div>
                  <h4 className="font-bold text-gray-900 mb-2">Comprehensive Data</h4>
                  <p className="text-gray-600">Access to prices, forecasts, market data, benchmarks, and quality metrics across 25+ commodities.</p>
                </div>
              </div>
              <div className="flex items-start">
                <Activity className="text-2xl text-green-600 mr-4 mt-1 h-6 w-6" />
                <div>
                  <h4 className="font-bold text-gray-900 mb-2">High Performance</h4>
                  <p className="text-gray-600">Redis caching ensures fast response times (&lt;600ms cached, &lt;1.2s uncached) with 99.5% uptime.</p>
                </div>
              </div>
              <div className="flex items-start">
                <Users className="text-2xl text-purple-600 mr-4 mt-1 h-6 w-6" />
                <div>
                  <h4 className="font-bold text-gray-900 mb-2">Developer Friendly</h4>
                  <p className="text-gray-600">Complete OpenAPI documentation with interactive examples, SDKs, and comprehensive guides.</p>
                </div>
              </div>
            </div>
          </div>
          
          <div className="text-center mt-8">
            <Link 
              href="/api/docs" 
              className="bg-blue-600 text-white px-8 py-3 rounded-lg font-semibold hover:bg-blue-700 transition duration-300 inline-flex items-center"
            >
              Explore API Documentation
              <ArrowRight className="ml-2 h-5 w-5" />
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <div>
              <div className="flex items-center mb-4">
                <Activity className="h-8 w-8 text-green-500 mr-2" />
                <span className="font-bold text-xl">ADIP</span>
              </div>
              <p className="text-gray-400 text-sm mb-4">
                Open-source agricultural data analytics for the global agro-processing community.
              </p>
              <div className="flex space-x-4">
                <a href="https://github.com/olachiamachukwu4-hub/ADIP" className="text-gray-400 hover:text-white">
                  <span className="sr-only">GitHub</span>
                  <svg className="h-6 w-6" fill="currentColor" viewBox="0 0 24 24">
                    <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                  </svg>
                </a>
              </div>
            </div>
            
            <div>
              <h4 className="font-bold mb-4">Platform</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><Link href="/dashboard" className="hover:text-white">Dashboards</Link></li>
                <li><Link href="/data-catalog" className="hover:text-white">Data Catalog</Link></li>
                <li><Link href="/analytics" className="hover:text-white">Analytics</Link></li>
                <li><Link href="/downloads" className="hover:text-white">Downloads</Link></li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-bold mb-4">API</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><Link href="/api/docs" className="hover:text-white">Documentation</Link></li>
                <li><a href="/api/v1/commodities" className="hover:text-white">Commodities</a></li>
                <li><a href="/api/v1/prices" className="hover:text-white">Prices</a></li>
                <li><a href="/api/v1/forecasts" className="hover:text-white">Forecasts</a></li>
              </ul>
            </div>
            
            <div>
              <h4 className="font-bold mb-4">Resources</h4>
              <ul className="space-y-2 text-sm text-gray-400">
                <li><Link href="/docs" className="hover:text-white">Documentation</Link></li>
                <li><a href="https://github.com/olachiamachukwu4-hub/ADIP" className="hover:text-white">GitHub</a></li>
                <li><a href="https://github.com/olachiamachukwu4-hub/ADIP/issues" className="hover:text-white">Support</a></li>
              </ul>
            </div>
          </div>
          
          <div className="border-t border-gray-800 mt-8 pt-8 text-center">
            <p className="text-gray-400 text-sm">
              © 2024 ADIP. Licensed under MIT License. Built with ❤️ for the global agro-processing community.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}