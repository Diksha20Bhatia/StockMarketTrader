'use client';

import { useParams } from 'next/navigation';
import { useState } from 'react';
import { useStockDetail } from '@/hooks/useStocks';
import { useWatchlist, useTransactions } from '@/hooks/usePortfolio';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import ProtectedRoute from '@/components/ProtectedRoute';

type TimeFrame = '1M' | '6M' | '1Y' | '5Y';

export default function StockDetailPage() {
  const params = useParams();
  const symbol = params.symbol as string;
  const [timeFrame, setTimeFrame] = useState<TimeFrame>('1M');
  const [buyQuantity, setBuyQuantity] = useState(1);
  const [sellQuantity, setSellQuantity] = useState(1);

  const {
    stock,
    priceHistory,
    fundamentals,
    technicals,
    news,
    loading,
    error,
    fetchPriceHistory,
  } = useStockDetail(symbol);

  const { addToWatchlist } = useWatchlist();
  const { addTransaction } = useTransactions();

  const handleTimeFrameChange = async (newTimeFrame: TimeFrame) => {
    setTimeFrame(newTimeFrame);
    await fetchPriceHistory(newTimeFrame);
  };

  const handleAddToWatchlist = async () => {
    try {
      await addToWatchlist(symbol);
      alert('Added to watchlist successfully!');
    } catch (err) {
      alert('Failed to add to watchlist');
    }
  };

  const handleBuy = async () => {
    if (!stock?.current_price) return;
    try {
      await addTransaction({
        stock_symbol: symbol,
        transaction_type: 'BUY',
        quantity: buyQuantity,
        price: stock.current_price,
      });
      alert(`Bought ${buyQuantity} shares successfully!`);
      setBuyQuantity(1);
    } catch (err) {
      alert('Failed to execute buy order');
    }
  };

  const handleSell = async () => {
    if (!stock?.current_price) return;
    try {
      await addTransaction({
        stock_symbol: symbol,
        transaction_type: 'SELL',
        quantity: sellQuantity,
        price: stock.current_price,
      });
      alert(`Sold ${sellQuantity} shares successfully!`);
      setSellQuantity(1);
    } catch (err) {
      alert('Failed to execute sell order');
    }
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

  if (error || !stock) {
    return (
      <ProtectedRoute>
        <div className="container mx-auto px-4 py-8">
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
            {error || 'Stock not found'}
          </div>
        </div>
      </ProtectedRoute>
    );
  }

  const chartData = priceHistory.map((item) => ({
    date: new Date(item.date).toLocaleDateString(),
    price: item.close,
    volume: item.volume,
  }));

  return (
    <ProtectedRoute>
      <div className="container mx-auto px-4 py-8">
        {/* Stock Header */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">{stock.company_name}</h1>
              <p className="text-lg text-gray-600">{stock.symbol}</p>
              <p className="text-sm text-gray-500 mt-1">{stock.sector}</p>
            </div>
            <div className="text-right">
              <p className="text-3xl font-bold text-gray-900">₹{stock.current_price?.toFixed(2)}</p>
              <p className={`text-lg ${(stock.day_change || 0) >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {(stock.day_change || 0) >= 0 ? '+' : ''}{stock.day_change?.toFixed(2)} ({stock.day_change_percent?.toFixed(2)}%)
              </p>
            </div>
          </div>
          <div className="mt-4 flex gap-2">
            <button
              onClick={handleAddToWatchlist}
              className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
            >
              Add to Watchlist
            </button>
          </div>
        </div>

        {/* Price Chart */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-xl font-bold text-gray-900">Price Chart</h2>
            <div className="flex gap-2">
              {(['1M', '6M', '1Y', '5Y'] as TimeFrame[]).map((tf) => (
                <button
                  key={tf}
                  onClick={() => handleTimeFrameChange(tf)}
                  className={`px-3 py-1 rounded ${
                    timeFrame === tf
                      ? 'bg-blue-600 text-white'
                      : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                  }`}
                >
                  {tf}
                </button>
              ))}
            </div>
          </div>
          <ResponsiveContainer width="100%" height={400}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="price" stroke="#2563eb" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          {/* Fundamentals */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Fundamentals</h2>
            {fundamentals ? (
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-600">P/E Ratio</p>
                  <p className="text-lg font-semibold">{fundamentals.pe_ratio?.toFixed(2) || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">P/B Ratio</p>
                  <p className="text-lg font-semibold">{fundamentals.pb_ratio?.toFixed(2) || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">ROE</p>
                  <p className="text-lg font-semibold">{fundamentals.roe?.toFixed(2)}%</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Debt/Equity</p>
                  <p className="text-lg font-semibold">{fundamentals.debt_to_equity?.toFixed(2) || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Revenue Growth</p>
                  <p className="text-lg font-semibold">{fundamentals.revenue_growth?.toFixed(2)}%</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Promoter Holding</p>
                  <p className="text-lg font-semibold">{fundamentals.promoter_holding?.toFixed(2)}%</p>
                </div>
              </div>
            ) : (
              <p className="text-gray-500">No fundamental data available</p>
            )}
          </div>

          {/* Technical Indicators */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Technical Indicators</h2>
            {technicals ? (
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-sm text-gray-600">RSI</p>
                  <p className="text-lg font-semibold">{technicals.rsi?.toFixed(2) || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">MACD</p>
                  <p className="text-lg font-semibold">{technicals.macd?.toFixed(2) || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">50 DMA</p>
                  <p className="text-lg font-semibold">₹{technicals.sma_50?.toFixed(2) || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">200 DMA</p>
                  <p className="text-lg font-semibold">₹{technicals.sma_200?.toFixed(2) || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Support</p>
                  <p className="text-lg font-semibold">₹{technicals.support_level?.toFixed(2) || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Resistance</p>
                  <p className="text-lg font-semibold">₹{technicals.resistance_level?.toFixed(2) || 'N/A'}</p>
                </div>
              </div>
            ) : (
              <p className="text-gray-500">No technical data available</p>
            )}
          </div>
        </div>

        {/* News Section */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Recent News</h2>
          {news && news.length > 0 ? (
            <div className="space-y-4">
              {news.map((item, index) => (
                <div key={index} className="border-b pb-4 last:border-b-0">
                  <div className="flex justify-between items-start">
                    <a
                      href={item.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-600 hover:underline font-medium flex-1"
                    >
                      {item.title}
                    </a>
                    <span
                      className={`ml-2 px-2 py-1 text-xs rounded ${
                        item.sentiment === 'BULLISH'
                          ? 'bg-green-100 text-green-800'
                          : item.sentiment === 'BEARISH'
                          ? 'bg-red-100 text-red-800'
                          : 'bg-gray-100 text-gray-800'
                      }`}
                    >
                      {item.sentiment}
                    </span>
                  </div>
                  <p className="text-sm text-gray-500 mt-1">
                    {new Date(item.published_at).toLocaleDateString()}
                  </p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500">No news available</p>
          )}
        </div>

        {/* Buy/Sell Actions */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-bold text-green-600 mb-4">Buy</h2>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">Quantity</label>
              <input
                type="number"
                min="1"
                value={buyQuantity}
                onChange={(e) => setBuyQuantity(parseInt(e.target.value) || 1)}
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-green-500"
              />
            </div>
            <p className="text-sm text-gray-600 mb-4">
              Total: ₹{((stock.current_price || 0) * buyQuantity).toFixed(2)}
            </p>
            <button
              onClick={handleBuy}
              className="w-full px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
            >
              Buy {buyQuantity} Share{buyQuantity > 1 ? 's' : ''}
            </button>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-bold text-red-600 mb-4">Sell</h2>
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">Quantity</label>
              <input
                type="number"
                min="1"
                value={sellQuantity}
                onChange={(e) => setSellQuantity(parseInt(e.target.value) || 1)}
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-red-500"
              />
            </div>
            <p className="text-sm text-gray-600 mb-4">
              Total: ₹{((stock.current_price || 0) * sellQuantity).toFixed(2)}
            </p>
            <button
              onClick={handleSell}
              className="w-full px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
            >
              Sell {sellQuantity} Share{sellQuantity > 1 ? 's' : ''}
            </button>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
}
