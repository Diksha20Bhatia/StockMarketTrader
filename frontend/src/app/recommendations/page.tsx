'use client';

import { useState, useEffect } from 'react';
import { useRecommendations } from '@/hooks/usePortfolio';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts';
import ProtectedRoute from '@/components/ProtectedRoute';

export default function RecommendationsPage() {
  const { history, accuracy, loading, error, fetchHistory, fetchAccuracy } = useRecommendations();
  const [dateFilter, setDateFilter] = useState<string>('');
  const [stockFilter, setStockFilter] = useState<string>('');
  const [typeFilter, setTypeFilter] = useState<string>('');

  useEffect(() => {
    fetchHistory();
    fetchAccuracy();
  }, []);

  const filteredHistory = history.filter((rec) => {
    const matchesDate = !dateFilter || rec.recommendation_date?.includes(dateFilter);
    const matchesStock = !stockFilter || rec.stock_symbol?.toLowerCase().includes(stockFilter.toLowerCase());
    const matchesType = !typeFilter || rec.recommendation_type === typeFilter;
    return matchesDate && matchesStock && matchesType;
  });

  // Prepare chart data for performance over time
  const performanceData = history
    .slice(0, 30)
    .reverse()
    .map((rec) => ({
      date: new Date(rec.recommendation_date).toLocaleDateString(),
      score: rec.ai_score,
      actual_return: rec.actual_return || 0,
    }));

  if (loading) {
    return (
      <ProtectedRoute>
        <div className="flex items-center justify-center min-h-screen">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      </ProtectedRoute>
    );
  }

  if (error) {
    return (
      <ProtectedRoute>
        <div className="container mx-auto px-4 py-8">
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">{error}</div>
        </div>
      </ProtectedRoute>
    );
  }

  return (
    <ProtectedRoute>
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">Recommendation History</h1>

        {/* Accuracy Metrics */}
        {accuracy && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-white rounded-lg shadow-md p-6">
              <p className="text-sm text-gray-600">Overall Accuracy</p>
              <p className="text-3xl font-bold text-blue-600">{accuracy.overall_accuracy?.toFixed(1)}%</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-6">
              <p className="text-sm text-gray-600">Long-Term Accuracy</p>
              <p className="text-3xl font-bold text-green-600">{accuracy.long_term_accuracy?.toFixed(1)}%</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-6">
              <p className="text-sm text-gray-600">Short-Term Accuracy</p>
              <p className="text-3xl font-bold text-purple-600">{accuracy.short_term_accuracy?.toFixed(1)}%</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-6">
              <p className="text-sm text-gray-600">Total Recommendations</p>
              <p className="text-3xl font-bold text-gray-900">{accuracy.total_recommendations || 0}</p>
            </div>
          </div>
        )}

        {/* Performance Chart */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Performance Over Time</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={performanceData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="score" stroke="#2563eb" name="AI Score" />
              <Line type="monotone" dataKey="actual_return" stroke="#10b981" name="Actual Return %" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Filters */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Filters</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Date</label>
              <input
                type="date"
                value={dateFilter}
                onChange={(e) => setDateFilter(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Stock Symbol</label>
              <input
                type="text"
                value={stockFilter}
                onChange={(e) => setStockFilter(e.target.value)}
                placeholder="Search by symbol..."
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Recommendation Type</label>
              <select
                value={typeFilter}
                onChange={(e) => setTypeFilter(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="">All Types</option>
                <option value="LONG_TERM">Long-Term</option>
                <option value="SHORT_TERM">Short-Term</option>
                <option value="AVOID">Avoid</option>
              </select>
            </div>
          </div>
          {(dateFilter || stockFilter || typeFilter) && (
            <button
              onClick={() => {
                setDateFilter('');
                setStockFilter('');
                setTypeFilter('');
              }}
              className="mt-4 text-blue-600 hover:underline text-sm"
            >
              Clear Filters
            </button>
          )}
        </div>

        {/* Recommendations Table */}
        <div className="bg-white rounded-lg shadow-md overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Stock</th>
                  <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase">Type</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">AI Score</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Suggested Price</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actual Return</th>
                  <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase">Outcome</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {filteredHistory.length === 0 ? (
                  <tr>
                    <td colSpan={7} className="px-6 py-12 text-center text-gray-500">
                      No recommendations found
                    </td>
                  </tr>
                ) : (
                  filteredHistory.map((rec) => (
                    <tr key={rec.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 text-sm">
                        {new Date(rec.recommendation_date).toLocaleDateString()}
                      </td>
                      <td className="px-6 py-4">
                        <div>
                          <p className="font-medium text-gray-900">{rec.stock_symbol}</p>
                          <p className="text-sm text-gray-500">{rec.company_name}</p>
                        </div>
                      </td>
                      <td className="px-6 py-4 text-center">
                        <span
                          className={`px-2 py-1 text-xs rounded ${
                            rec.recommendation_type === 'LONG_TERM'
                              ? 'bg-blue-100 text-blue-800'
                              : rec.recommendation_type === 'SHORT_TERM'
                              ? 'bg-green-100 text-green-800'
                              : 'bg-red-100 text-red-800'
                          }`}
                        >
                          {rec.recommendation_type?.replace('_', '-')}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-right font-medium">{rec.ai_score}/100</td>
                      <td className="px-6 py-4 text-right">₹{rec.suggested_price?.toFixed(2) || 'N/A'}</td>
                      <td className={`px-6 py-4 text-right font-medium ${
                        (rec.actual_return || 0) >= 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {rec.actual_return !== undefined && rec.actual_return !== null
                          ? `${rec.actual_return >= 0 ? '+' : ''}${rec.actual_return.toFixed(2)}%`
                          : 'Pending'}
                      </td>
                      <td className="px-6 py-4 text-center">
                        {rec.outcome ? (
                          <span
                            className={`px-2 py-1 text-xs rounded ${
                              rec.outcome === 'SUCCESS'
                                ? 'bg-green-100 text-green-800'
                                : rec.outcome === 'FAILURE'
                                ? 'bg-red-100 text-red-800'
                                : 'bg-gray-100 text-gray-800'
                            }`}
                          >
                            {rec.outcome}
                          </span>
                        ) : (
                          <span className="text-gray-400 text-xs">Pending</span>
                        )}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        {/* Accuracy by Type Chart */}
        {accuracy && accuracy.accuracy_by_type && (
          <div className="bg-white rounded-lg shadow-md p-6 mt-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Accuracy by Recommendation Type</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={accuracy.accuracy_by_type}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="type" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey="accuracy" fill="#2563eb" name="Accuracy %" />
                <Bar dataKey="count" fill="#10b981" name="Total Count" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </ProtectedRoute>
  );
}
