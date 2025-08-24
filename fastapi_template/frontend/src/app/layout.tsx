import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import { Navbar } from '@/components/layout/Navbar';
import { Toaster } from 'react-hot-toast';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'ADIP - Agro-Processing Data Insights Portal',
  description: 'Open-source agricultural data analytics platform delivering commodity pricing, supply chain insights, and efficiency benchmarks for the agro-processing sector.',
  keywords: 'agriculture, commodity prices, forecasting, agricultural data, supply chain, agro-processing',
  authors: [{ name: 'ADIP Team' }],
  openGraph: {
    title: 'ADIP - Agro-Processing Data Insights Portal',
    description: 'Comprehensive agricultural data analytics with price forecasts and market intelligence',
    type: 'website',
    images: ['/images/adip-preview.png'],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'ADIP - Agro-Processing Data Insights Portal',
    description: 'Comprehensive agricultural data analytics with price forecasts and market intelligence',
    images: ['/images/adip-preview.png'],
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={`${inter.className} bg-gray-50`}>
        <Navbar />
        <main className="min-h-screen">
          {children}
        </main>
        <Toaster 
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: '#363636',
              color: '#fff',
            },
            success: {
              style: {
                background: '#10B981',
              },
            },
            error: {
              style: {
                background: '#EF4444',
              },
            },
          }}
        />
      </body>
    </html>
  );
}