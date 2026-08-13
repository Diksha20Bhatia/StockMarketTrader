'use client';

import { useState } from 'react';
import useSWR from 'swr';
import { TrendingUp, TrendingDown, AlertTriangle, RefreshCw } from 'lucide-react';

const fetcher = (url: string) => fetch(url).then((res) => res.json());

interface Recommendation {
  id: number;
  stock: {
    symbol: string;
    name: string;
    sector: string;
  };
  score: number;
  explanation: string;
  recommendation_type: 'LONG_TERM' | 'SHORT_TERM' | 'AVOID';
  target_price?: number;
  current_price: number;
  day_change_percent: number;
}

interface RecommendationListProps {
  title: string;
  type: 'LONG_TERM' | 'SHORT_TERM' | 'AVOID';
  icon: React.ReactNode;
  colorClass: string;
}

function RecommendationList({ title, type, icon, colorClass }: RecommendationListProps) {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
  const { data, error, isLoading } = useSWR<{ recommendations: Recommendation[] }>(
    `${apiUrl}/api/recommendations?type=${type}`,
    fetcher
  );

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center gap-2 mb-4">
          {icon}
          <h2 className="text-xl font-bold">{title}</h2>
        </div>
        <div className="animate-pulse space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-24 bg-gray-200 rounded"></div>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6">
        <div className="flex items-center gap-2 mb-4">
          {icon}
          <h2 className="text-xl font-bold">{title}</h2>
        </div>
        <div className="text-red-500">Failed to load recommendations</div>
      </div>
    );
  }

  const recommendations = data?.recommendations || [];

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center gap-2 mb-4">
        {icon}
        <h2 className="text-xl font-bold">{title}</h2>
        <span className="ml-auto text-sm text-gray-500">{recommendations.length} stocks</span>
      </div>
      
      <div className="space-y-4">
        {recommendations.length === 0 ? (
          <p className="text-gray-500 text-center py-8">No recommendations available</p>
        ) : (
          recommendations.map((rec) => (
            <div
              key={rec.id}
              className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer"
            >
              <div className="flex items-start justify-between mb-2">
                <div>
                  <h3 className="font-semibold text-lg">{rec.stock.symbol}</h3>
                  <p className="text-sm text-gray-600">{rec.stock.name}</p>
                  <p className="text-xs text-gray-500">{rec.stock.sector}</p>
                </div>
                <div className="text-right">
                  <div className={`text-2xl font-bold ${colorClass}`}>
                    {rec.score}
                  </div>
                  <div className="text-xs text-gray-500">AI Score</div>
                </div>
              </div>
              
              <div className="flex items-center gap-4 mb-2 text-sm">
                <div>
                  <span className="text-gray-600">Current: </span>
                  <span className="font-semibold">₹{rec.current_price.toFixed(2)}</span>
                </div>
                <div className={rec.day_change_percent >= 0 ? 'text-green-600' : 'text-red-600'}>
                  {rec.day_change_percent >= 0 ? '+' : ''}{rec.day_change_percent.toFixed(2)}%
                </div>
                {rec.target_price && (
                  <div>
                    <span className="text-gray-600">Target: </span>
                    <span className="font-semibold">₹{rec.target_price.toFixed(2)}</span>
                  </div>
                )}
              </div>
              
              <p className="text-sm text-gray-700 leading-relaxed">
                {rec.explanation}
              </p>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default function Dashboard() {
  const [lastRefresh, setLastRefresh] = useState(new Date());

  const handleRefresh = () => {
    setLastRefresh(new Date());
    window.location.reload();
  };

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold text-gray-900 mb-2">
              AI Stock Investment Dashboard
            </h1>
            <p className="text-gray-600">
              Daily AI-powered recommendations for Indian markets (NSE/BSE)
            </p>
          </div>
          <button
            onClick={handleRefresh}
            className="flex items-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            <RefreshCw className="w-4 h-4" />
            Refresh
          </button>
        </div>
        <div className="mt-4 text-sm text-gray-500">
          Last updated: {lastRefresh.toLocaleString()}
        </div>
      </div>

      {/* Recommendation Lists */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <RecommendationList
          title="Long-Term Investment Picks"
          type="LONG_TERM"
          icon={<TrendingUp className="w-6 h-6 text-green-600" />}
          colorClass="text-green-600"
        />
        
        <RecommendationList
          title="Short-Term/Swing Trade Picks"
          type="SHORT_TERM"
          icon={<TrendingUp className="w-6 h-6 text-blue-600" />}
          colorClass="text-blue-600"
        />
        
        <RecommendationList
          title="Stocks to Avoid"
          type="AVOID"
          icon={<AlertTriangle className="w-6 h-6 text-red-600" />}
          colorClass="text-red-600"
        />
      </div>

      {/* Info Banner */}
      <div className="mt-8 bg-blue-50 border border-blue-200 rounded-lg p-6">
        <h3 className="font-semibold text-blue-900 mb-2">How AI Scores Work</h3>
        <p className="text-blue-800 text-sm">
          Each stock receives a score from 0-100 based on three factors:
        </p>
        <ul className="mt-2 text-blue-800 text-sm space-y-1 list-disc list-inside">
          <li><strong>Fundamentals (40%)</strong>: PE ratio, ROE, debt levels, revenue growth</li>
          <li><strong>Technicals (30%)</strong>: RSI, MACD, moving averages, support/resistance</li>
          <li><strong>Sentiment (30%)</strong>: Recent news analysis and market sentiment</li>
        </ul>
        <p className="mt-3 text-xs text-blue-700">
          <strong>Disclaimer:</strong> These are AI-generated suggestions based on data analysis. 
          Always do your own research and consult a financial advisor before making investment decisions.
        </p>
      </div>
    </div>
  );
}