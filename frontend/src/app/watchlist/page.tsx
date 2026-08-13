'use client';

import { useState } from 'react';
import { useWatchlist } from '@/hooks/usePortfolio';
import { useTransactions } from '@/hooks/usePortfolio';
import ProtectedRoute from '@/components/ProtectedRoute';

export default function WatchlistPage() {
  const { watchlist, loading, error, removeFromWatchlist, setAlert } = useWatchlist();
  const { addTransaction } = useTransactions();
  const [showAlertModal, setShowAlertModal] = useState(false);
  const [selectedStock, setSelectedStock] = useState<string>('');
  const [targetPrice, setTargetPrice] = useState<number>(0);
  const [alertType, setAlertType] = useState<'ABOVE' | 'BELOW'>('ABOVE');
  const [buyQuantity, setBuyQuantity] = useState<number>(1);

  const handleRemove = async (symbol: string) => {
    if (confirm(`Remove ${symbol} from watchlist?`)) {
      try {
        await removeFromWatchlist(symbol);
      } catch (err) {
        alert('Failed to remove from watchlist');
      }
    }
  };

  const handleSetAlert = async () => {
    try {
      await setAlert(selectedStock, targetPrice, alertType);
      setShowAlertModal(false);
      setSelectedStock('');
      setTargetPrice(0);
      alert('Price alert set successfully!');
    } catch (err) {
      alert('Failed to set price alert');
    }
  };

  const handleQuickBuy = async (symbol: string, price: number) => {
    try {
      await addTransaction({
        stock_symbol: symbol,
        transaction_type: 'BUY',
        quantity: buyQuantity,
        price: price,
      });
      alert(`Bought ${buyQuantity} shares of ${symbol} successfully!`);
    } catch (err) {
      alert('Failed to execute buy order');
    }
  };

  const exportWatchlist = () => {
    const csvContent = [
      ['Stock', 'Company', 'Current Price', 'Day Change', 'Day Change %', 'Target Price', 'Alert Type'].join(','),
      ...watchlist.map((item) =>
        [
          item.stock_symbol,
          item.company_name,
          item.current_price.toFixed(2),
          item.day_change.toFixed(2),
          item.day_change_percent.toFixed(2),
          item.target_price?.toFixed(2) || 'N/A',
          item.alert_type || 'N/A',
        ].join(',')
      ),
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `watchlist_${new Date().toISOString().split('T')[0]}.csv`;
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
          <h1 className="text-3xl font-bold text-gray-900">My Watchlist</h1>
          <button
            onClick={exportWatchlist}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            Export Watchlist
          </button>
        </div>

        {watchlist.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <p className="text-gray-500 text-lg">Your watchlist is empty</p>
            <p className="text-gray-400 mt-2">Add stocks to track their performance</p>
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow-md overflow-hidden">
            <div className="overflow-x-auto">
              <table className="min-w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Stock</th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Current Price</th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Day Change</th>
                    <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Day Change %</th>
                    <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase">Alert</th>
                    <th className="px-6 py-3 text-center text-xs font-medium text-gray-500 uppercase">Actions</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {watchlist.map((item) => (
                    <tr key={item.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4">
                        <div>
                          <p className="font-medium text-gray-900">{item.stock_symbol}</p>
                          <p className="text-sm text-gray-500">{item.company_name}</p>
                        </div>
                      </td>
                      <td className="px-6 py-4 text-right font-medium">₹{item.current_price.toFixed(2)}</td>
                      <td className={`px-6 py-4 text-right font-medium ${
                        item.day_change >= 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {item.day_change >= 0 ? '+' : ''}₹{item.day_change.toFixed(2)}
                      </td>
                      <td className={`px-6 py-4 text-right font-medium ${
                        item.day_change_percent >= 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {item.day_change_percent >= 0 ? '+' : ''}{item.day_change_percent.toFixed(2)}%
                      </td>
                      <td className="px-6 py-4 text-center">
                        {item.target_price ? (
                          <div className="text-sm">
                            <p className="font-medium">₹{item.target_price.toFixed(2)}</p>
                            <p className="text-xs text-gray-500">{item.alert_type}</p>
                          </div>
                        ) : (
                          <button
                            onClick={() => {
                              setSelectedStock(item.stock_symbol);
                              setTargetPrice(item.current_price);
                              setShowAlertModal(true);
                            }}
                            className="text-blue-600 hover:underline text-sm"
                          >
                            Set Alert
                          </button>
                        )}
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex justify-center gap-2">
                          <button
                            onClick={() => handleQuickBuy(item.stock_symbol, item.current_price)}
                            className="px-3 py-1 bg-green-600 text-white text-sm rounded hover:bg-green-700"
                          >
                            Quick Buy
                          </button>
                          <button
                            onClick={() => handleRemove(item.stock_symbol)}
                            className="px-3 py-1 bg-red-600 text-white text-sm rounded hover:bg-red-700"
                          >
                            Remove
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Alert Modal */}
        {showAlertModal && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 w-full max-w-md">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Set Price Alert</h2>
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">Stock</label>
                <input
                  type="text"
                  value={selectedStock}
                  disabled
                  className="w-full px-3 py-2 border border-gray-300 rounded bg-gray-50"
                />
              </div>
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">Target Price (₹)</label>
                <input
                  type="number"
                  value={targetPrice}
                  onChange={(e) => setTargetPrice(parseFloat(e.target.value) || 0)}
                  className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div className="mb-4">
                <label className="block text-sm font-medium text-gray-700 mb-2">Alert Type</label>
                <select
                  value={alertType}
                  onChange={(e) => setAlertType(e.target.value as 'ABOVE' | 'BELOW')}
                  className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="ABOVE">Above Target Price</option>
                  <option value="BELOW">Below Target Price</option>
                </select>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={handleSetAlert}
                  className="flex-1 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                >
                  Set Alert
                </button>
                <button
                  onClick={() => setShowAlertModal(false)}
                  className="flex-1 px-4 py-2 bg-gray-300 text-gray-700 rounded hover:bg-gray-400"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </ProtectedRoute>
  );
}
