'use client';

import { useState } from 'react';
import { usePortfolio, useTransactions } from '@/hooks/usePortfolio';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import ProtectedRoute from '@/components/ProtectedRoute';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D', '#FFC658', '#FF6B6B'];

export default function PortfolioPage() {
  const { holdings, metrics, loading, error } = usePortfolio();
  const { transactions, fetchTransactions } = useTransactions();
  const [showTransactions, setShowTransactions] = useState(false);

  const exportPortfolio = () => {
    const csvContent = [
      ['Stock', 'Quantity', 'Avg Price', 'Current Price', 'Invested', 'Current Value', 'P&L', 'P&L %'].join(','),
      ...holdings.map((h) =>
        [
          h.stock_symbol,
          h.quantity,
          h.average_price.toFixed(2),
          h.current_price.toFixed(2),
          h.invested_value.toFixed(2),
          h.current_value.toFixed(2),
          h.unrealized_gain_loss.toFixed(2),
          h.unrealized_gain_loss_percent.toFixed(2),
        ].join(',')
      ),
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `portfolio_${new Date().toISOString().split('T')[0]}.csv`;
    a.click();
  };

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
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold text-gray-900">My Portfolio</h1>
          <button
            onClick={exportPortfolio}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            Export Portfolio
          </button>
        </div>

        {/* Portfolio Summary */}
        {metrics && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-white rounded-lg shadow-md p-6">
              <p className="text-sm text-gray-600">Total Invested</p>
              <p className="text-2xl font-bold text-gray-900">₹{metrics.total_invested.toFixed(2)}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-6">
              <p className="text-sm text-gray-600">Current Value</p>
              <p className="text-2xl font-bold text-gray-900">₹{metrics.total_current_value.toFixed(2)}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-6">
              <p className="text-sm text-gray-600">Total P&L</p>
              <p className={`text-2xl font-bold ${metrics.total_gain_loss >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                ₹{metrics.total_gain_loss.toFixed(2)}
              </p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-6">
              <p className="text-sm text-gray-600">Total P&L %</p>
              <p className={`text-2xl font-bold ${metrics.total_gain_loss_percent >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {metrics.total_gain_loss_percent.toFixed(2)}%
              </p>
            </div>
          </div>
        )}

        {/* Holdings Table */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Holdings</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Stock</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Qty</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Avg Price</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Current Price</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Invested</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Current Value</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">P&L</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">P&L %</th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {holdings.map((holding) => (
                  <tr key={holding.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4">
                      <div>
                        <p className="font-medium text-gray-900">{holding.stock_symbol}</p>
                        <p className="text-sm text-gray-500">{holding.company_name}</p>
                      </div>
                    </td>
                    <td className="px-6 py-4 text-right">{holding.quantity}</td>
                    <td className="px-6 py-4 text-right">₹{holding.average_price.toFixed(2)}</td>
                    <td className="px-6 py-4 text-right">₹{holding.current_price.toFixed(2)}</td>
                    <td className="px-6 py-4 text-right">₹{holding.invested_value.toFixed(2)}</td>
                    <td className="px-6 py-4 text-right">₹{holding.current_value.toFixed(2)}</td>
                    <td className={`px-6 py-4 text-right font-medium ${
                      holding.unrealized_gain_loss >= 0 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      ₹{holding.unrealized_gain_loss.toFixed(2)}
                    </td>
                    <td className={`px-6 py-4 text-right font-medium ${
                      holding.unrealized_gain_loss_percent >= 0 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      {holding.unrealized_gain_loss_percent.toFixed(2)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Charts */}
        {metrics && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
            {/* Sector Allocation */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Sector Allocation</h2>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={metrics.sector_allocation}
                    dataKey="percentage"
                    nameKey="sector"
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    label={(entry) => `${entry.sector}: ${entry.percentage.toFixed(1)}%`}
                  >
                    {metrics.sector_allocation.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* Stock Allocation */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Stock Allocation</h2>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={metrics.stock_allocation}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="stock_symbol" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="percentage" fill="#2563eb" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Transaction History */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-bold text-gray-900">Transaction History</h2>
            <button
              onClick={() => setShowTransactions(!showTransactions)}
              className="text-blue-600 hover:underline"
            >
              {showTransactions ? 'Hide' : 'Show'} Transactions
            </button>
          </div>
          {showTransactions && (
            <div className="overflow-x-auto">
              <table className="min-w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Stock</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Qty</th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Price</th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Total</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {transactions.map((txn) => (
                    <tr key={txn.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 text-sm">
                        {new Date(txn.transaction_date).toLocaleDateString()}
                      </td>
                      <td className="px-6 py-4">
                        <div>
                          <p className="font-medium text-gray-900">{txn.stock_symbol}</p>
                          <p className="text-sm text-gray-500">{txn.company_name}</p>
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <span className={`px-2 py-1 text-xs rounded ${
                          txn.transaction_type === 'BUY'
                            ? 'bg-green-100 text-green-800'
                            : 'bg-red-100 text-red-800'
                        }`}>
                          {txn.transaction_type}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-right">{txn.quantity}</td>
                      <td className="px-6 py-4 text-right">₹{txn.price.toFixed(2)}</td>
                      <td className="px-6 py-4 text-right font-medium">₹{txn.total_amount.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </ProtectedRoute>
  );
}
