'use client';

import { useState } from 'react';
import { apiClient } from '@/lib/api';
import ProtectedRoute from '@/components/ProtectedRoute';

type RiskProfile = 'CONSERVATIVE' | 'BALANCED' | 'AGGRESSIVE';

interface InvestmentPlan {
  allocation_summary: {
    long_term_allocation: number;
    short_term_allocation: number;
    cash_reserve: number;
  };
  stock_recommendations: Array<{
    stock_symbol: string;
    company_name: string;
    recommendation_type: 'LONG_TERM' | 'SHORT_TERM';
    suggested_amount: number;
    suggested_percentage: number;
    ai_score: number;
    rationale: string;
    holding_duration?: string;
    target_price?: number;
    expected_cagr?: number;
    entry_price?: number;
    stop_loss?: number;
    timeframe?: string;
  }>;
  diversification_rules: {
    max_stock_allocation: number;
    max_sector_allocation: number;
  };
}

export default function InvestmentPlanningPage() {
  const [totalCapital, setTotalCapital] = useState<number>(100000);
  const [monthlySIP, setMonthlySIP] = useState<number>(0);
  const [riskProfile, setRiskProfile] = useState<RiskProfile>('BALANCED');
  const [maxStockAllocation, setMaxStockAllocation] = useState<number>(10);
  const [maxSectorAllocation, setMaxSectorAllocation] = useState<number>(25);
  const [plan, setPlan] = useState<InvestmentPlan | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const generatePlan = async () => {
    try {
      setLoading(true);
      setError(null);
      const result = await apiClient.getInvestmentPlan({
        total_capital: totalCapital,
        monthly_sip: monthlySIP || undefined,
        risk_profile: riskProfile,
        max_stock_allocation: maxStockAllocation,
        max_sector_allocation: maxSectorAllocation,
      });
      setPlan(result);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate investment plan');
    } finally {
      setLoading(false);
    }
  };

  const calculateExpectedReturns = () => {
    if (!plan) return { min: 0, max: 0, avg: 0 };
    const avgCAGR = plan.stock_recommendations
      .filter((r) => r.expected_cagr)
      .reduce((sum, r) => sum + (r.expected_cagr || 0), 0) / plan.stock_recommendations.length;
    return {
      min: totalCapital * (1 + (avgCAGR - 5) / 100),
      max: totalCapital * (1 + (avgCAGR + 5) / 100),
      avg: totalCapital * (1 + avgCAGR / 100),
    };
  };

  const expectedReturns = calculateExpectedReturns();

  return (
    <ProtectedRoute>
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">Investment Planning</h1>

        {/* Input Form */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Investment Parameters</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Total Investable Capital (₹)</label>
              <input
                type="number"
                value={totalCapital}
                onChange={(e) => setTotalCapital(parseFloat(e.target.value) || 0)}
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Monthly SIP (₹) - Optional</label>
              <input
                type="number"
                value={monthlySIP}
                onChange={(e) => setMonthlySIP(parseFloat(e.target.value) || 0)}
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Risk Profile</label>
              <select
                value={riskProfile}
                onChange={(e) => setRiskProfile(e.target.value as RiskProfile)}
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="CONSERVATIVE">Conservative</option>
                <option value="BALANCED">Balanced</option>
                <option value="AGGRESSIVE">Aggressive</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Max Stock Allocation (%)</label>
              <input
                type="number"
                min="1"
                max="100"
                value={maxStockAllocation}
                onChange={(e) => setMaxStockAllocation(parseFloat(e.target.value) || 10)}
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Max Sector Allocation (%)</label>
              <input
                type="number"
                min="1"
                max="100"
                value={maxSectorAllocation}
                onChange={(e) => setMaxSectorAllocation(parseFloat(e.target.value) || 25)}
                className="w-full px-3 py-2 border border-gray-300 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
          <button
            onClick={generatePlan}
            disabled={loading}
            className="mt-6 px-6 py-3 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400"
          >
            {loading ? 'Generating Plan...' : 'Generate Investment Plan'}
          </button>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">{error}</div>
        )}

        {plan && (
          <>
            {/* Allocation Summary */}
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Allocation Summary</h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Long-Term Allocation</p>
                  <p className="text-2xl font-bold text-blue-600">
                    ₹{plan.allocation_summary.long_term_allocation.toFixed(2)}
                  </p>
                  <p className="text-sm text-gray-500">
                    {((plan.allocation_summary.long_term_allocation / totalCapital) * 100).toFixed(1)}%
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Short-Term Allocation</p>
                  <p className="text-2xl font-bold text-green-600">
                    ₹{plan.allocation_summary.short_term_allocation.toFixed(2)}
                  </p>
                  <p className="text-sm text-gray-500">
                    {((plan.allocation_summary.short_term_allocation / totalCapital) * 100).toFixed(1)}%
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Cash Reserve</p>
                  <p className="text-2xl font-bold text-gray-600">
                    ₹{plan.allocation_summary.cash_reserve.toFixed(2)}
                  </p>
                  <p className="text-sm text-gray-500">
                    {((plan.allocation_summary.cash_reserve / totalCapital) * 100).toFixed(1)}%
                  </p>
                </div>
              </div>
            </div>

            {/* Stock Recommendations */}
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Stock-Wise Recommendations</h2>
              <div className="space-y-4">
                {plan.stock_recommendations.map((rec, index) => (
                  <div key={index} className="border rounded-lg p-4">
                    <div className="flex justify-between items-start mb-2">
                      <div>
                        <h3 className="text-lg font-bold text-gray-900">{rec.stock_symbol}</h3>
                        <p className="text-sm text-gray-600">{rec.company_name}</p>
                      </div>
                      <div className="text-right">
                        <span
                          className={`px-3 py-1 rounded text-sm font-medium ${
                            rec.recommendation_type === 'LONG_TERM'
                              ? 'bg-blue-100 text-blue-800'
                              : 'bg-green-100 text-green-800'
                          }`}
                        >
                          {rec.recommendation_type === 'LONG_TERM' ? 'Long-Term' : 'Short-Term'}
                        </span>
                        <p className="text-sm text-gray-600 mt-1">Score: {rec.ai_score}/100</p>
                      </div>
                    </div>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-3">
                      <div>
                        <p className="text-xs text-gray-600">Suggested Amount</p>
                        <p className="font-semibold">₹{rec.suggested_amount.toFixed(2)}</p>
                      </div>
                      <div>
                        <p className="text-xs text-gray-600">Allocation %</p>
                        <p className="font-semibold">{rec.suggested_percentage.toFixed(2)}%</p>
                      </div>
                      {rec.holding_duration && (
                        <div>
                          <p className="text-xs text-gray-600">Holding Duration</p>
                          <p className="font-semibold">{rec.holding_duration}</p>
                        </div>
                      )}
                      {rec.expected_cagr && (
                        <div>
                          <p className="text-xs text-gray-600">Expected CAGR</p>
                          <p className="font-semibold text-green-600">{rec.expected_cagr.toFixed(2)}%</p>
                        </div>
                      )}
                      {rec.entry_price && (
                        <div>
                          <p className="text-xs text-gray-600">Entry Price</p>
                          <p className="font-semibold">₹{rec.entry_price.toFixed(2)}</p>
                        </div>
                      )}
                      {rec.target_price && (
                        <div>
                          <p className="text-xs text-gray-600">Target Price</p>
                          <p className="font-semibold text-green-600">₹{rec.target_price.toFixed(2)}</p>
                        </div>
                      )}
                      {rec.stop_loss && (
                        <div>
                          <p className="text-xs text-gray-600">Stop Loss</p>
                          <p className="font-semibold text-red-600">₹{rec.stop_loss.toFixed(2)}</p>
                        </div>
                      )}
                      {rec.timeframe && (
                        <div>
                          <p className="text-xs text-gray-600">Timeframe</p>
                          <p className="font-semibold">{rec.timeframe}</p>
                        </div>
                      )}
                    </div>
                    <div className="bg-gray-50 rounded p-3">
                      <p className="text-sm font-medium text-gray-700 mb-1">Rationale:</p>
                      <p className="text-sm text-gray-600">{rec.rationale}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Diversification Rules */}
            <div className="bg-white rounded-lg shadow-md p-6 mb-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Diversification Rules</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="bg-blue-50 rounded p-4">
                  <p className="text-sm text-gray-700 mb-1">Maximum Stock Allocation</p>
                  <p className="text-2xl font-bold text-blue-600">{plan.diversification_rules.max_stock_allocation}%</p>
                  <p className="text-xs text-gray-600 mt-1">No single stock should exceed this percentage</p>
                </div>
                <div className="bg-green-50 rounded p-4">
                  <p className="text-sm text-gray-700 mb-1">Maximum Sector Allocation</p>
                  <p className="text-2xl font-bold text-green-600">{plan.diversification_rules.max_sector_allocation}%</p>
                  <p className="text-xs text-gray-600 mt-1">No single sector should exceed this percentage</p>
                </div>
              </div>
            </div>

            {/* Expected Returns */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Expected Returns (1 Year)</h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <p className="text-sm text-gray-600">Conservative Estimate</p>
                  <p className="text-2xl font-bold text-gray-700">₹{expectedReturns.min.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Average Estimate</p>
                  <p className="text-2xl font-bold text-blue-600">₹{expectedReturns.avg.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">Optimistic Estimate</p>
                  <p className="text-2xl font-bold text-green-600">₹{expectedReturns.max.toFixed(2)}</p>
                </div>
              </div>
              <p className="text-xs text-gray-500 mt-4">
                * These are estimates based on historical data and AI analysis. Actual returns may vary.
              </p>
            </div>
          </>
        )}
      </div>
    </ProtectedRoute>
  );
}
