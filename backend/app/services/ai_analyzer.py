from sqlalchemy.orm import Session
from typing import List, Dict
from datetime import datetime, date
import asyncio
from app.db import models
from .mcp_client import MCPClient
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
import os

class AIAnalyzer:
    """
    AI-powered stock analyzer using LangGraph for orchestration
    and MCP servers for data fetching.
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.mcp_client = MCPClient()
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            temperature=0.3,
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
    
    async def generate_daily_recommendations(self) -> List[models.Recommendation]:
        """
        Generate AI-powered daily stock recommendations.
        Returns recommendations for long-term, short-term, and avoid categories.
        """
        # Get list of stocks to analyze (top 50 by market cap for now)
        stocks = self.db.query(models.Stock).order_by(
            models.Stock.market_cap.desc()
        ).limit(50).all()
        
        recommendations = []
        
        # Analyze each stock using LangGraph agent
        for stock in stocks:
            try:
                analysis = await self._analyze_stock(stock.symbol)
                
                if analysis:
                    rec = models.Recommendation(
                        stock_symbol=stock.symbol,
                        recommendation_type=analysis["type"],
                        score=analysis["score"],
                        reasoning=analysis["reasoning"],
                        entry_price=analysis.get("entry_price"),
                        target_price=analysis.get("target_price"),
                        stop_loss=analysis.get("stop_loss"),
                        holding_duration=analysis.get("holding_duration"),
                        expected_return=analysis.get("expected_return"),
                        created_at=datetime.utcnow()
                    )
                    
                    self.db.add(rec)
                    recommendations.append(rec)
            
            except Exception as e:
                print(f"Error analyzing {stock.symbol}: {e}")
                continue
        
        self.db.commit()
        return recommendations
    
    async def _analyze_stock(self, symbol: str) -> Dict | None:
        """
        Analyze a single stock using LangGraph agent with MCP tool integration.
        """
        # Define agent state
        class AgentState(dict):
            stock_symbol: str
            price_data: dict | None
            fundamentals: dict | None
            technicals: dict | None
            news_sentiment: dict | None
            analysis_result: dict | None
        
        # Define agent workflow
        workflow = StateGraph(AgentState)
        
        # Node: Fetch price data
        async def fetch_price_data(state: AgentState):
            price_data = await self.mcp_client.call_tool(
                "market-data-mcp",
                "get_stock_price",
                {"symbol": state["stock_symbol"]}
            )
            state["price_data"] = price_data
            return state
        
        # Node: Fetch fundamentals
        async def fetch_fundamentals(state: AgentState):
            fundamentals = await self.mcp_client.call_tool(
                "market-data-mcp",
                "get_fundamentals",
                {"symbol": state["stock_symbol"]}
            )
            state["fundamentals"] = fundamentals
            return state
        
        # Node: Fetch technical indicators
        async def fetch_technicals(state: AgentState):
            technicals = await self.mcp_client.call_tool(
                "market-data-mcp",
                "get_technical_indicators",
                {"symbol": state["stock_symbol"]}
            )
            state["technicals"] = technicals
            return state
        
        # Node: Fetch and analyze news sentiment
        async def fetch_news_sentiment(state: AgentState):
            news = await self.mcp_client.call_tool(
                "news-mcp",
                "search_news",
                {"query": state["stock_symbol"], "limit": 10}
            )
            
            # Summarize news sentiment using LLM
            if news and news.get("articles"):
                summary = await self.mcp_client.call_tool(
                    "news-mcp",
                    "summarize_news",
                    {"articles": news["articles"]}
                )
                state["news_sentiment"] = summary
            else:
                state["news_sentiment"] = {"sentiment": "neutral", "summary": "No recent news"}
            
            return state
        
        # Node: AI analysis and scoring
        async def ai_analysis(state: AgentState):
            # Prepare context for LLM
            context = f"""
            Stock: {state['stock_symbol']}
            
            Price Data:
            {state.get('price_data', {})}
            
            Fundamentals:
            {state.get('fundamentals', {})}
            
            Technical Indicators:
            {state.get('technicals', {})}
            
            News Sentiment:
            {state.get('news_sentiment', {})}
            """
            
            system_prompt = """
            You are an expert stock analyst for Indian markets (NSE/BSE).
            
            Analyze the provided stock data and generate:
            1. Recommendation type: "long_term", "short_term", or "avoid"
            2. Score (0-100): Higher is better for long/short term, lower for avoid
            3. Plain-English reasoning (2-3 sentences)
            4. For long_term: holding_duration (e.g., "3-5 years"), expected_return (CAGR %)
            5. For short_term: entry_price, target_price, stop_loss, holding_duration (e.g., "2-4 weeks")
            
            Consider:
            - Fundamentals: PE, PB, ROE, debt/equity, revenue growth, promoter holding
            - Technicals: RSI, MACD, moving averages, support/resistance
            - News sentiment: Recent developments, market perception
            - Risk factors: Volatility, sector trends, market conditions
            
            Return JSON format:
            {
                "type": "long_term" | "short_term" | "avoid",
                "score": 0-100,
                "reasoning": "...",
                "entry_price": float (optional),
                "target_price": float (optional),
                "stop_loss": float (optional),
                "holding_duration": "...",
                "expected_return": float (optional, CAGR % for long-term)
            }
            """
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=context)
            ]
            
            response = await self.llm.ainvoke(messages)
            
            # Parse LLM response (assuming JSON format)
            import json
            try:
                analysis_result = json.loads(response.content)
                state["analysis_result"] = analysis_result
            except json.JSONDecodeError:
                # Fallback if LLM doesn't return valid JSON
                state["analysis_result"] = {
                    "type": "avoid",
                    "score": 50,
                    "reasoning": "Unable to generate analysis"
                }
            
            return state
        
        # Build workflow graph
        workflow.add_node("fetch_price", fetch_price_data)
        workflow.add_node("fetch_fundamentals", fetch_fundamentals)
        workflow.add_node("fetch_technicals", fetch_technicals)
        workflow.add_node("fetch_news", fetch_news_sentiment)
        workflow.add_node("analyze", ai_analysis)
        
        # Define edges (parallel data fetching, then analysis)
        workflow.set_entry_point("fetch_price")
        workflow.add_edge("fetch_price", "fetch_fundamentals")
        workflow.add_edge("fetch_fundamentals", "fetch_technicals")
        workflow.add_edge("fetch_technicals", "fetch_news")
        workflow.add_edge("fetch_news", "analyze")
        workflow.add_edge("analyze", END)
        
        # Compile and run
        app = workflow.compile()
        
        initial_state = AgentState(
            stock_symbol=symbol,
            price_data=None,
            fundamentals=None,
            technicals=None,
            news_sentiment=None,
            analysis_result=None
        )
        
        try:
            final_state = await app.ainvoke(initial_state)
            return final_state.get("analysis_result")
        except Exception as e:
            print(f"Error in LangGraph workflow for {symbol}: {e}")
            return None
    
    async def get_stock_detail(self, symbol: str) -> Dict:
        """
        Get comprehensive stock detail for detail view.
        """
        # Fetch all data in parallel
        price_task = self.mcp_client.call_tool(
            "market-data-mcp",
            "get_stock_price",
            {"symbol": symbol}
        )
        
        fundamentals_task = self.mcp_client.call_tool(
            "market-data-mcp",
            "get_fundamentals",
            {"symbol": symbol}
        )
        
        technicals_task = self.mcp_client.call_tool(
            "market-data-mcp",
            "get_technical_indicators",
            {"symbol": symbol}
        )
        
        news_task = self.mcp_client.call_tool(
            "news-mcp",
            "search_news",
            {"query": symbol, "limit": 10}
        )
        
        price_data, fundamentals, technicals, news = await asyncio.gather(
            price_task,
            fundamentals_task,
            technicals_task,
            news_task
        )
        
        return {
            "symbol": symbol,
            "price_data": price_data,
            "fundamentals": fundamentals,
            "technicals": technicals,
            "news": news
        }
