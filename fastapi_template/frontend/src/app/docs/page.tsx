'use client';

import React from 'react';
import Link from 'next/link';
import { 
  BookOpen, 
  Code, 
  Database, 
  BarChart3, 
  FileText,
  ExternalLink,
  ArrowRight,
  CheckCircle,
  Info,
  AlertTriangle
} from 'lucide-react';
import { Card } from '@/components/ui/Card';

const documentationSections = [
  {
    title: 'Getting Started',
    description: 'Quick start guide and basic concepts',
    icon: BookOpen,
    color: 'blue',
    items: [
      { name: 'Introduction to ADIP', href: '#intro' },
      { name: 'System Requirements', href: '#requirements' },
      { name: 'Installation Guide', href: '#installation' },
      { name: 'First Steps', href: '#first-steps' }
    ]
  },
  {
    title: 'API Reference',
    description: 'Complete API documentation and examples',
    icon: Code,
    color: 'green',
    items: [
      { name: 'Authentication', href: '#auth' },
      { name: 'Commodities API', href: '#commodities-api' },
      { name: 'Prices API', href: '#prices-api' },
      { name: 'Forecasts API', href: '#forecasts-api' }
    ]
  },
  {
    title: 'Data Dictionary',
    description: 'Database schema and data structures',
    icon: Database,
    color: 'purple',
    items: [
      { name: 'Table Structures', href: '#tables' },
      { name: 'Data Types', href: '#data-types' },
      { name: 'Relationships', href: '#relationships' },
      { name: 'Quality Metrics', href: '#quality' }
    ]
  },
  {
    title: 'Analytics Guide',
    description: 'Understanding forecasts and analysis',
    icon: BarChart3,
    color: 'orange',
    items: [
      { name: 'Methodology', href: '#methodology' },
      { name: 'Model Performance', href: '#performance' },
      { name: 'Risk Analysis', href: '#risk' },
      { name: 'Benchmarking', href: '#benchmarks' }
    ]
  }
];

const quickStartSteps = [
  {
    step: 1,
    title: 'Get API Access',
    description: 'Register for API access and obtain your authentication key',
    action: 'Sign Up'
  },
  {
    step: 2,
    title: 'Explore Data',
    description: 'Browse available datasets and understand the data structure',
    action: 'View Catalog'
  },
  {
    step: 3,
    title: 'Make First Call',
    description: 'Test the API with a simple commodity prices request',
    action: 'Try API'
  },
  {
    step: 4,
    title: 'Build Integration',
    description: 'Integrate ADIP data into your application or workflow',
    action: 'Read Guide'
  }
];

export default function DocsPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Documentation
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Everything you need to know about using the Agro-Processing Data Insights Portal
          </p>
        </div>

        {/* Quick Start */}
        <Card title="Quick Start Guide" className="mb-12">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {quickStartSteps.map((step, index) => (
              <div key={index} className="text-center">
                <div className="flex items-center justify-center w-12 h-12 bg-blue-600 text-white rounded-full mx-auto mb-4 font-bold text-lg">
                  {step.step}
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{step.title}</h3>
                <p className="text-sm text-gray-600 mb-4">{step.description}</p>
                <button className="text-blue-600 hover:text-blue-800 font-medium text-sm">
                  {step.action} →
                </button>
              </div>
            ))}
          </div>
        </Card>

        {/* Documentation Sections */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-12">
          {documentationSections.map((section, index) => {
            const Icon = section.icon;
            const colorClasses = {
              blue: 'text-blue-600 bg-blue-100',
              green: 'text-green-600 bg-green-100',
              purple: 'text-purple-600 bg-purple-100',
              orange: 'text-orange-600 bg-orange-100'
            };

            return (
              <Card key={index} className="hover:shadow-lg transition-shadow duration-200" hover>
                <div className="flex items-center mb-4">
                  <div className={`p-3 rounded-lg ${colorClasses[section.color as keyof typeof colorClasses]}`}>
                    <Icon className="h-6 w-6" />
                  </div>
                  <div className="ml-4">
                    <h3 className="text-lg font-bold text-gray-900">{section.title}</h3>
                    <p className="text-sm text-gray-600">{section.description}</p>
                  </div>
                </div>
                <ul className="space-y-2">
                  {section.items.map((item, itemIndex) => (
                    <li key={itemIndex}>
                      <a
                        href={item.href}
                        className="flex items-center text-sm text-gray-600 hover:text-blue-600 transition-colors duration-200"
                      >
                        <ArrowRight className="h-4 w-4 mr-2" />
                        {item.name}
                      </a>
                    </li>
                  ))}
                </ul>
              </Card>
            );
          })}
        </div>

        {/* Popular Resources */}
        <Card title="Popular Resources" className="mb-12">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow duration-200">
              <Code className="h-8 w-8 text-blue-600 mb-3" />
              <h4 className="font-semibold text-gray-900 mb-2">API Examples</h4>
              <p className="text-sm text-gray-600 mb-4">
                Ready-to-use code examples in multiple programming languages
              </p>
              <a href="#examples" className="text-blue-600 hover:text-blue-800 font-medium text-sm">
                View Examples →
              </a>
            </div>

            <div className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow duration-200">
              <BarChart3 className="h-8 w-8 text-green-600 mb-3" />
              <h4 className="font-semibold text-gray-900 mb-2">Use Cases</h4>
              <p className="text-sm text-gray-600 mb-4">
                Real-world scenarios and implementation patterns
              </p>
              <a href="#use-cases" className="text-green-600 hover:text-green-800 font-medium text-sm">
                Explore Cases →
              </a>
            </div>

            <div className="border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow duration-200">
              <FileText className="h-8 w-8 text-purple-600 mb-3" />
              <h4 className="font-semibold text-gray-900 mb-2">FAQs</h4>
              <p className="text-sm text-gray-600 mb-4">
                Frequently asked questions and troubleshooting
              </p>
              <a href="#faq" className="text-purple-600 hover:text-purple-800 font-medium text-sm">
                Read FAQs →
              </a>
            </div>
          </div>
        </Card>

        {/* Interactive API Explorer */}
        <Card title="Interactive API Explorer" className="mb-12">
          <div className="bg-gray-900 rounded-lg p-6 text-white">
            <div className="flex items-center justify-between mb-4">
              <h4 className="text-lg font-semibold">Try the API</h4>
              <span className="text-green-400 text-sm">● Live</span>
            </div>
            <div className="space-y-3 text-sm">
              <div>
                <span className="text-gray-400">GET</span>
                <span className="ml-3 text-blue-300">https://api.adip.org/v1/commodities</span>
              </div>
              <div className="bg-gray-800 rounded p-3">
                <div className="text-gray-400 mb-2">Response:</div>
                <pre className="text-green-300 text-xs">
{`{
  "items": [
    {
      "commodity_id": "550e8400-e29b-41d4-a716-446655440001",
      "name": "Maize",
      "category": "cereals",
      "unit_of_measure": "kg"
    }
  ],
  "total": 25,
  "page": 1
}`}
                </pre>
              </div>
            </div>
            <div className="mt-4 flex space-x-4">
              <a
                href="/api/docs"
                className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              >
                <ExternalLink className="h-4 w-4 mr-2" />
                Open API Docs
              </a>
              <button className="flex items-center px-4 py-2 border border-gray-600 text-gray-300 rounded-lg hover:bg-gray-800 transition-colors">
                <Code className="h-4 w-4 mr-2" />
                Try in Browser
              </button>
            </div>
          </div>
        </Card>

        {/* Support & Community */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <Card title="Need Help?">
            <div className="space-y-4">
              <div className="flex items-start">
                <Info className="h-5 w-5 text-blue-600 mr-3 mt-0.5" />
                <div>
                  <h4 className="font-medium text-gray-900">Documentation Issues</h4>
                  <p className="text-sm text-gray-600">Found an error or missing information?</p>
                  <a href="https://github.com/olachiamachukwu4-hub/ADIP/issues" className="text-blue-600 hover:text-blue-800 text-sm">
                    Report on GitHub →
                  </a>
                </div>
              </div>

              <div className="flex items-start">
                <CheckCircle className="h-5 w-5 text-green-600 mr-3 mt-0.5" />
                <div>
                  <h4 className="font-medium text-gray-900">Feature Requests</h4>
                  <p className="text-sm text-gray-600">Suggest new features or improvements</p>
                  <a href="https://github.com/olachiamachukwu4-hub/ADIP/discussions" className="text-green-600 hover:text-green-800 text-sm">
                    Join Discussion →
                  </a>
                </div>
              </div>

              <div className="flex items-start">
                <AlertTriangle className="h-5 w-5 text-orange-600 mr-3 mt-0.5" />
                <div>
                  <h4 className="font-medium text-gray-900">Technical Support</h4>
                  <p className="text-sm text-gray-600">Get help with implementation</p>
                  <a href="mailto:support@adip.org" className="text-orange-600 hover:text-orange-800 text-sm">
                    Contact Support →
                  </a>
                </div>
              </div>
            </div>
          </Card>

          <Card title="Contributing">
            <div className="space-y-4">
              <p className="text-gray-600 text-sm">
                ADIP is an open-source project. We welcome contributions from the community!
              </p>
              
              <div className="space-y-3">
                <a
                  href="https://github.com/olachiamachukwu4-hub/ADIP"
                  className="flex items-center text-gray-700 hover:text-gray-900"
                >
                  <ExternalLink className="h-4 w-4 mr-2" />
                  <span className="text-sm">View on GitHub</span>
                </a>
                
                <a
                  href="https://github.com/olachiamachukwu4-hub/ADIP/blob/main/CONTRIBUTING.md"
                  className="flex items-center text-gray-700 hover:text-gray-900"
                >
                  <FileText className="h-4 w-4 mr-2" />
                  <span className="text-sm">Contributing Guidelines</span>
                </a>
                
                <a
                  href="https://github.com/olachiamachukwu4-hub/ADIP/blob/main/LICENSE"
                  className="flex items-center text-gray-700 hover:text-gray-900"
                >
                  <CheckCircle className="h-4 w-4 mr-2" />
                  <span className="text-sm">MIT License</span>
                </a>
              </div>

              <div className="pt-4 border-t border-gray-200">
                <p className="text-xs text-gray-500">
                  Built with ❤️ for the global agro-processing community
                </p>
              </div>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}