'use client';

import React, { useState } from 'react';
import { 
  Download, 
  FileText, 
  Database, 
  Search,
  CheckCircle,
  FileSpreadsheet
} from 'lucide-react';
import { Card } from '@/components/ui/Card';
import toast from 'react-hot-toast';

interface DownloadItem {
  id: string;
  title: string;
  description: string;
  type: 'dataset' | 'report' | 'analysis';
  format: 'csv' | 'xlsx' | 'pdf' | 'json';
  size: string;
  lastUpdated: string;
  downloads: number;
  category: string;
}

const downloadItems: DownloadItem[] = [
  {
    id: '1',
    title: 'Global Commodity Prices Dataset',
    description: 'Complete historical price data for all tracked commodities',
    type: 'dataset',
    format: 'csv',
    size: '45.2 MB',
    lastUpdated: '2024-08-24',
    downloads: 1247,
    category: 'prices'
  },
  {
    id: '2',
    title: 'Monthly Market Analysis Report',
    description: 'Comprehensive analysis of market trends and forecasts',
    type: 'report',
    format: 'pdf',
    size: '12.8 MB',
    lastUpdated: '2024-08-23',
    downloads: 892,
    category: 'analysis'
  },
  {
    id: '3',
    title: 'Production Statistics by Country',
    description: 'Annual production data aggregated by country and commodity',
    type: 'dataset',
    format: 'xlsx',
    size: '8.4 MB',
    lastUpdated: '2024-08-20',
    downloads: 623,
    category: 'production'
  },
  {
    id: '4',
    title: 'Price Volatility Analysis',
    description: 'Statistical analysis of price volatility patterns',
    type: 'analysis',
    format: 'pdf',
    size: '5.2 MB',
    lastUpdated: '2024-08-22',
    downloads: 445,
    category: 'analysis'
  },
  {
    id: '5',
    title: 'Market Directory',
    description: 'Complete directory of tracked markets with contact information',
    type: 'dataset',
    format: 'json',
    size: '2.1 MB',
    lastUpdated: '2024-08-24',
    downloads: 334,
    category: 'markets'
  }
];

export default function DownloadsPage() {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [selectedFormat, setSelectedFormat] = useState('all');

  const filteredItems = downloadItems.filter(item => {
    const matchesSearch = item.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         item.description.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesCategory = selectedCategory === 'all' || item.category === selectedCategory;
    const matchesFormat = selectedFormat === 'all' || item.format === selectedFormat;
    
    return matchesSearch && matchesCategory && matchesFormat;
  });

  const handleDownload = (item: DownloadItem) => {
    toast.success(`Downloading ${item.title}...`);
    // In a real app, this would trigger the actual download
  };

  const getFileIcon = (format: string) => {
    switch (format) {
      case 'csv':
      case 'xlsx':
        return <FileSpreadsheet className="h-6 w-6 text-green-600" />;
      case 'pdf':
        return <FileText className="h-6 w-6 text-red-600" />;
      case 'json':
        return <Database className="h-6 w-6 text-blue-600" />;
      default:
        return <FileText className="h-6 w-6 text-gray-600" />;
    }
  };

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'dataset':
        return 'bg-blue-100 text-blue-800';
      case 'report':
        return 'bg-green-100 text-green-800';
      case 'analysis':
        return 'bg-purple-100 text-purple-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Downloads</h1>
          <p className="text-gray-600 mt-2">
            Access datasets, reports, and analysis documents
          </p>
        </div>

        {/* Filters */}
        <Card className="mb-8">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 h-5 w-5" />
              <input
                type="text"
                placeholder="Search downloads..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="all">All Categories</option>
              <option value="prices">Prices</option>
              <option value="production">Production</option>
              <option value="markets">Markets</option>
              <option value="analysis">Analysis</option>
            </select>

            <select
              value={selectedFormat}
              onChange={(e) => setSelectedFormat(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="all">All Formats</option>
              <option value="csv">CSV</option>
              <option value="xlsx">Excel</option>
              <option value="pdf">PDF</option>
              <option value="json">JSON</option>
            </select>
          </div>
        </Card>

        {/* Downloads Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {filteredItems.map((item) => (
            <Card key={item.id} className="hover:shadow-lg transition-shadow duration-200" hover>
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center">
                  {getFileIcon(item.format)}
                  <div className="ml-3">
                    <h3 className="font-bold text-gray-900">{item.title}</h3>
                    <p className="text-sm text-gray-500 capitalize">
                      {item.type} • {item.format.toUpperCase()}
                    </p>
                  </div>
                </div>
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${getTypeColor(item.type)}`}>
                  {item.type}
                </span>
              </div>

              <p className="text-gray-600 text-sm mb-4">
                {item.description}
              </p>

              <div className="grid grid-cols-2 gap-4 mb-4 text-sm">
                <div>
                  <span className="text-gray-500">Size:</span>
                  <span className="ml-2 font-medium">{item.size}</span>
                </div>
                <div>
                  <span className="text-gray-500">Downloads:</span>
                  <span className="ml-2 font-medium">{item.downloads.toLocaleString()}</span>
                </div>
                <div>
                  <span className="text-gray-500">Updated:</span>
                  <span className="ml-2 font-medium">{new Date(item.lastUpdated).toLocaleDateString()}</span>
                </div>
                <div>
                  <span className="text-gray-500">Format:</span>
                  <span className="ml-2 font-medium">{item.format.toUpperCase()}</span>
                </div>
              </div>

              <div className="flex items-center justify-between pt-4 border-t border-gray-200">
                <div className="flex items-center text-sm text-gray-500">
                  <CheckCircle className="h-4 w-4 mr-1 text-green-500" />
                  Ready for download
                </div>
                <button
                  onClick={() => handleDownload(item)}
                  className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors duration-200"
                >
                  <Download className="h-4 w-4 mr-2" />
                  Download
                </button>
              </div>
            </Card>
          ))}
        </div>

        {/* Empty State */}
        {filteredItems.length === 0 && (
          <div className="text-center py-12">
            <Download className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No downloads found</h3>
            <p className="text-gray-600 mb-4">Try adjusting your search or filter criteria.</p>
            <button
              onClick={() => {
                setSearchTerm('');
                setSelectedCategory('all');
                setSelectedFormat('all');
              }}
              className="text-blue-600 hover:text-blue-800 font-medium"
            >
              Clear all filters
            </button>
          </div>
        )}

        {/* API Access Section */}
        <Card title="API Access" className="mt-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div>
              <h4 className="font-semibold text-gray-900 mb-3">Programmatic Access</h4>
              <p className="text-gray-600 text-sm mb-4">
                Access our datasets programmatically through our REST API for automated downloads and real-time data integration.
              </p>
              <div className="bg-gray-900 rounded-lg p-4 text-white text-sm">
                <div className="text-green-400 mb-2"># Download latest prices</div>
                <code>curl -X GET &quot;https://api.adip.org/v1/prices/latest&quot; \</code><br />
                <code className="ml-4">-H &quot;Authorization: Bearer YOUR_API_KEY&quot;</code>
              </div>
            </div>
            <div>
              <h4 className="font-semibold text-gray-900 mb-3">Bulk Downloads</h4>
              <p className="text-gray-600 text-sm mb-4">
                For large datasets or historical data, contact our team for bulk download options and custom data exports.
              </p>
              <div className="space-y-2">
                <a
                  href="/api/docs"
                  className="block w-full text-center bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition-colors"
                >
                  View API Documentation
                </a>
                <button className="block w-full text-center border border-gray-300 text-gray-700 py-2 px-4 rounded-lg hover:bg-gray-50 transition-colors">
                  Request Bulk Access
                </button>
              </div>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}