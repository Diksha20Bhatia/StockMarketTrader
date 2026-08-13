'use client';

import { useState, useEffect } from 'react';
import { apiClient } from '@/lib/api';

interface Stock {
  id: number;
  symbol: string;
  company_name: string;
  sector: string;
  market_cap?: number;
  current_price?: number;
  day_change?: number;
  day_change_percent?: number;
}

interface PriceHistory {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

interface Fundamentals {
  pe_ratio?: number;
  pb_ratio?: number;
  roe?: number;
  debt_to_equity?: number;
  revenue_growth?: number;
  promoter_holding?: number;
  eps?: number;
  dividend_yield?: number;
}

interface TechnicalIndicators {
  rsi?: number;
  macd?: number;
  macd_signal?: number;
  sma_50?: number;
  sma_200?: number;
  support_level?: number;
  resistance_level?: number;
}

interface NewsItem {
  title: string;
  url: string;
  published_at: string;
  sentiment: 'BULLISH' | 'NEUTRAL' | 'BEARISH';
  sentiment_score?: number;
}

export function useStocks() {
  const [stocks, setStocks] = useState<Stock[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchStocks = async (skip: number = 0, limit: number = 100) => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getStocks(skip, limit);
      setStocks(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch stocks';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const searchStocks = async (query: string) => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.searchStocks(query);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to search stocks';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  return {
    stocks,
    loading,
    error,
    fetchStocks,
    searchStocks,
  };
}

export function useStockDetail(symbol: string) {
  const [stock, setStock] = useState<Stock | null>(null);
  const [priceHistory, setPriceHistory] = useState<PriceHistory[]>([]);
  const [fundamentals, setFundamentals] = useState<Fundamentals | null>(null);
  const [technicals, setTechnicals] = useState<TechnicalIndicators | null>(null);
  const [news, setNews] = useState<NewsItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchStockDetail = async () => {
    try {
      setLoading(true);
      setError(null);
      const stockData = await apiClient.getStockBySymbol(symbol);
      setStock(stockData);
      return stockData;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch stock details';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const fetchPriceHistory = async (period: string = '1M') => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getStockPriceHistory(symbol, period);
      setPriceHistory(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch price history';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const fetchFundamentals = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getStockFundamentals(symbol);
      setFundamentals(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch fundamentals';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const fetchTechnicals = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getStockTechnicals(symbol);
      setTechnicals(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch technical indicators';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const fetchNews = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await apiClient.getStockNews(symbol);
      setNews(data);
      return data;
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch news';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const fetchAllStockData = async (period: string = '1M') => {
    try {
      setLoading(true);
      setError(null);
      await Promise.all([
        fetchStockDetail(),
        fetchPriceHistory(period),
        fetchFundamentals(),
        fetchTechnicals(),
        fetchNews(),
      ]);
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || 'Failed to fetch stock data';
      setError(errorMessage);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (symbol) {
      fetchAllStockData();
    }
  }, [symbol]);

  return {
    stock,
    priceHistory,
    fundamentals,
    technicals,
    news,
    loading,
    error,
    fetchStockDetail,
    fetchPriceHistory,
    fetchFundamentals,
    fetchTechnicals,
    fetchNews,
    fetchAllStockData,
  };
}
