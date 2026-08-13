'use client';

import { useState, useEffect } from 'react';
import { apiClient } from '@/lib/api';

interface PortfolioHolding {
  id: number;
  stock_symbol: string;
  company_name: string;
  quantity: number;
  average_price: number;
  current_price: number;
  invested_value: number;
  current_value: number;
  unrealized_gain_loss: number;
  unrealized_gain_loss_percent: number;
  sector?: string;
}

interface PortfolioMetrics {
  total_invested: number;
  total_current_value: number;
  total_gain_loss: number;
  total_gain_loss_percent: number;
  sector_allocation: { sector: string; percentage: number; value: number }[];
  stock_allocation: { stock_symbol: string; percentage: number; value: number }[];
}

interface Transaction {
  id: number;
  stock_symbol: string;
  company_name: string;
  transaction_type: 'BUY' | 'SELL';
  quantity: number;
  price: number;
  total_amount: number;
  transaction_date: string;
  created_at: string;
}

interface WatchlistItem {
  id: number;
  stock_symbol: string;
  company_name: string;
  current_price: number;
  day_change: number;
  day_change_percent: number;
  target_price?: number;
  alert_type?: 'ABOVE' | 'BELOW';
  added_at: string;
}

export function usePortfolio() {
  const [holdings, setHoldings] = useState<PortfolioHolding[]>([]);
  const [metrics, setMetrics] = useState<PortfolioMetrics | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchPortfolio = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getPortfolio();
      setHoldings(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch portfolio';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const fetchMetrics = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getPortfolioMetrics();
      setMetrics(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch portfolio metrics';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const refreshPortfolio = async () => {
    await Promise.all([fetchPortfolio(), fetchMetrics()]);
  };

  useEffect(() => {
    refreshPortfolio();
  }, []);

  return {
    holdings,
    metrics,
    loading,
    error,
    fetchPortfolio,
    fetchMetrics,
    refreshPortfolio,
  };
}

export function useTransactions() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchTransactions = async (skip: number = 0, limit: number = 50) => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getTransactionHistory(skip, limit);
      setTransactions(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch transactions';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const addTransaction = async (data: {
    stock_symbol: string;
    transaction_type: 'BUY' | 'SELL';
    quantity: number;
    price: number;
    transaction_date?: string;
  }) => {
    try {
      setLoading(true);
      setError(null);
      const result = await apiClient.addTransaction(data);
      // Refresh transactions after adding
      await fetchTransactions();
      return result;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to add transaction';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTransactions();
  }, []);

  return {
    transactions,
    loading,
    error,
    fetchTransactions,
    addTransaction,
  };
}

export function useWatchlist() {
  const [watchlist, setWatchlist] = useState<WatchlistItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchWatchlist = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getWatchlist();
      setWatchlist(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch watchlist';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const addToWatchlist = async (stock_symbol: string) => {
    try {
      setLoading(true);
      setError(null);
      await apiClient.addToWatchlist(stock_symbol);
      // Refresh watchlist after adding
      await fetchWatchlist();
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to add to watchlist';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const removeFromWatchlist = async (stock_symbol: string) => {
    try {
      setLoading(true);
      setError(null);
      await apiClient.removeFromWatchlist(stock_symbol);
      // Refresh watchlist after removing
      await fetchWatchlist();
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to remove from watchlist';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const setAlert = async (stock_symbol: string, target_price: number, alert_type: 'ABOVE' | 'BELOW') => {
    try {
      setLoading(true);
      setError(null);
      await apiClient.setWatchlistAlert(stock_symbol, target_price, alert_type);
      // Refresh watchlist after setting alert
      await fetchWatchlist();
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to set alert';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWatchlist();
  }, []);

  return {
    watchlist,
    loading,
    error,
    fetchWatchlist,
    addToWatchlist,
    removeFromWatchlist,
    setAlert,
  };
}

export function useRecommendations() {
  const [recommendations, setRecommendations] = useState<any[]>([]);
  const [history, setHistory] = useState<any[]>([]);
  const [accuracy, setAccuracy] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchRecommendations = async (type?: 'LONG_TERM' | 'SHORT_TERM' | 'AVOID') => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getRecommendations(type);
      setRecommendations(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch recommendations';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const fetchHistory = async (skip: number = 0, limit: number = 50) => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getRecommendationHistory(skip, limit);
      setHistory(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch recommendation history';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const fetchAccuracy = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getRecommendationAccuracy();
      setAccuracy(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch accuracy metrics';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const generateRecommendations = async () => {
    try {
      setLoading(true);
      setError(null);
      await apiClient.generateRecommendations();
      // Refresh recommendations after generating
      await fetchRecommendations();
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to generate recommendations';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  return {
    recommendations,
    history,
    accuracy,
    loading,
    error,
    fetchRecommendations,
    fetchHistory,
    fetchAccuracy,
    generateRecommendations,
  };
}
