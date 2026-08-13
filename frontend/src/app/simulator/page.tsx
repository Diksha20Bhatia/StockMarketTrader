'use client';

import { useState } from 'react';
import { apiClient } from '@/lib/api';
import { useStocks } from '@/hooks/useStocks';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import ProtectedRoute from '@/components/ProtectedRoute';

interface SimulationResult {
  stock_symbol: string;
  company_name: string;
  current_price: number;
  investment_amount: number;
  shares: number;
  scenarios: {
    conservative: { value: number; return_pct: number };
    moderate: { value: number; return_pct: number };
    optimistic: { value: number; return_pct: number };
  };
  risk_level: string;
  volatility: number;
  historical_avg_return: number;
}

export default function SimulatorPage() {
  const { searchStocks } = useStocks();
  const [stockSymbol, setStockSymbol] = useState<string>('');
  const [amount, setAmount] = useState<number>(10000);
  const [result, setResult] = useState<SimulationResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [showSearch, setShowSearch] = useState(false);

  const handleSearch = async (query: string) => {
    if (query.length < 2) {
      setSearchResults([]);
      return;
    }
    try {
      const results = await searchStocks(query);
      setSearchResults(results);
      setShowSearch(true);
    } catch (err) {
      console.error('Search failed:', err);
    }
  };

  const selectStock = (symbol: string) => {
    setStockSymbol(symbol);
    setShowSearch(false);
    setSearchResults([]);
  };

  const runSimulation = async () => {
    if (!stockSymbol || amount <= 0) {
      setError('Please select a stock and enter a valid amount');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const simulationResult = await apiClient.simulateInvestment(stockSymbol, amount);
      setResult(simulationResult);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to run simulation');
    } finally {
      setLoading(false);
    }
  };

  const chartData = result
    ? [
        {
          scenario: 'Conservative',
          value: result.scenarios.conservative.value,
          return: result.scenarios.conservative.return_pct,
        },
        {
          scenario: 'Moderate',
          value: result.scenarios.moderate.value,
          return: result.scenarios.moderate.return_pct,
        },
        {
          scenario: 'Optimistic',
          value: result.scenarios.optimistic.value,
          return: result.scenarios.optimistic.return_pct,
        },
      ]
    : [];

  return (
    <ProtectedRoute>
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">Investment Simulator</h1>

        {/* Input Form */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Simulation Parameters</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="relative">
              <label className="block text-sm font-medium text-gray-700 mb-2">Stock Symbol</label>
              <input
                type="text"
                value={stockSymbol}
                onChange={(e) => {
                  setStockSymbol(e.target.value);
                  handleSearch(e.target.value);
                }}
                placeholder="Search for a stock..."
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              {showSearch && searchResults.length > 0 && (
                <div className="absolute z-10 w-full mt-1 bg-white border border-gray-300 rounded-md shadow-lg max-h-60 overflow-y-auto">
                  {searchResults.map((stock) => (
                    <div
                      key={stock.symbol}
                      onClick={() => selectStock(stock.symbol)}
                      className="px-4 py-2 hover:bg-gray-100 cursor-pointer"
                    >
                      <p className="font-medium">{stock.symbol}</p>
                      <p className="text-sm text-gray-600">{stock.company_name}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Investment Amount (₹)</label>
              <input
                type="number"
                value={amount}
                onChange={(e) => setAmount(parseFloat(e.target.value) || 0)}
                min="1"
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
          <button
            onClick={runSimulation}
            disabled={loading}
            className="mt-6 px-6 py-3 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400"
          >
            {loading ? 'Running Simulation...' : 'Run Simulation'}
          </button>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">{error}</div>
        )}

        {result && (
          <>
            {/* Stock Info */}
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Stock Information</h2>
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Stock</p>
                  <p className="text-lg font-bold">{result.stock_symbol}</p>
                  <p className="text-sm text-gray-500">{result.company_name}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Current Price</p>
                  <p className="text-lg font-bold">₹{result.current_price.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Shares</p>
                  <p className="text-lg font-bold">{result.shares.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Risk Level</p>
                  <p className={`text-lg font-bold ${
                    result.risk_level === 'HIGH' ? 'text-red-600' :
                    result.risk_level === 'MEDIUM' ? 'text-yellow-600' : 'text-green-600'
                  }`}>
                    {result.risk_level}
                  </p>
                </div>
              </div>
            </div>

            {/* Projected Outcomes */}
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Projected Outcomes (1 Year)</h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
                <div className="bg-red-50 rounded-lg p-4">
                  <p className="text-sm text-gray-600 mb-1">Conservative Scenario</p>
                  <p className="text-2xl font-bold text-gray-900">₹{result.scenarios.conservative.value.toFixed(2)}</p>
                  <p className={`text-sm font-medium ${
                    result.scenarios.conservative.return_pct >= 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {result.scenarios.conservative.return_pct >= 0 ? '+' : ''}
                    {result.scenarios.conservative.return_pct.toFixed(2)}%
                  </p>
                </div>
                <div className="bg-yellow-50 rounded-lg p-4">
                  <p className="text-sm text-gray-600 mb-1">Moderate Scenario</p>
                  <p className="text-2xl font-bold text-gray-900">₹{result.scenarios.moderate.value.toFixed(2)}</p>
                  <p className={`text-sm font-medium ${
                    result.scenarios.moderate.return_pct >= 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {result.scenarios.moderate.return_pct >= 0 ? '+' : ''}
                    {result.scenarios.moderate.return_pct.toFixed(2)}%
                  </p>
                </div>
                <div className="bg-green-50 rounded-lg p-4">
                  <p className="text-sm text-gray-600 mb-1">Optimistic Scenario</p>
                  <p className="text-2xl font-bold text-gray-900">₹{result.scenarios.optimistic.value.toFixed(2)}</p>
                  <p className={`text-sm font-medium ${
                    result.scenarios.optimistic.return_pct >= 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {result.scenarios.optimistic.return_pct >= 0 ? '+' : ''}
                    {result.scenarios.optimistic.return_pct.toFixed(2)}%
                  </p>
                </div>
              </div>

              {/* Chart */}
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="scenario" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="value" fill="#2563eb" name="Projected Value (₹)" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Risk Metrics */}
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Risk Metrics</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Volatility</p>
                  <p className="text-lg font-bold">{result.volatility.toFixed(2)}%</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Historical Average Return</p>
                  <p className={`text-lg font-bold ${
                    result.historical_avg_return >= 0 ? 'text-green-600' : 'text-red-600'
                  }`}>
                    {result.historical_avg_return >= 0 ? '+' : ''}{result.historical_avg_return.toFixed(2)}%
                  </p>
                </div>
              </div>
            </div>

            {/* Disclaimer */}
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
              <h3 className="text-lg font-bold text-yellow-900 mb-2">⚠️ Important Disclaimer</h3>
              <ul className="text-sm text-yellow-800 space-y-1">
                <li>• These projections are estimates based on historical data and statistical models</li>
                <li>• Past performance does not guarantee future results</li>
                <li>• Actual returns may vary significantly from these projections</li>
                <li>• Stock market investments carry inherent risks including loss of principal</li>
                <li>• This simulation is for educational purposes only and should not be considered financial advice</li>
                <li>• Please consult a qualified financial advisor before making investment decisions</li>
              </ul>
            </div>
          </>
        )}
      </div>
    </ProtectedRoute>
  );
}
