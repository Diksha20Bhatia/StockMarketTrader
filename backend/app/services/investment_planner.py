from sqlalchemy.orm import Session
from typing import List, Dict
from datetime import datetime, date
from app.db import models
import math

class InvestmentPlanner:
    """
    AI-powered investment planning service.
    Generates allocation suggestions based on capital, risk profile, and recommendations.
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    async def generate_plan(self, 
                           total_capital: float,
                           monthly_sip: float | None,
                           risk_profile: str,
                           max_single_stock_pct: float,
                           max_single_sector_pct: float,
                           recommendations: Dict) -> Dict:
        """
        Generate investment allocation plan.
        """
        # Define allocation ratios based on risk profile
        allocation_ratios = {
            "conservative": {"long_term": 85, "short_term": 10, "reserve": 5},
            "balanced": {"long_term": 70, "short_term": 25, "reserve": 5},
            "aggressive": {"long_term": 50, "short_term": 45, "reserve": 5}
        }
        
        ratios = allocation_ratios[risk_profile]
        
        long_term_amount = total_capital * (ratios["long_term"] / 100)
        short_term_amount = total_capital * (ratios["short_term"] / 100)
        reserve_amount = total_capital * (ratios["reserve"] / 100)
        
        # Get top recommendations
        long_term_recs = sorted(
            recommendations["long_term"],
            key=lambda x: x.score,
            reverse=True
        )[:10]  # Top 10 long-term picks
        
        short_term_recs = sorted(
            recommendations["short_term"],
            key=lambda x: x.score,
            reverse=True
        )[:5]  # Top 5 short-term picks
        
        allocations = []
        
        # Allocate long-term
        allocations.extend(
            await self._allocate_stocks(
                long_term_recs,
                long_term_amount,
                max_single_stock_pct,
                max_single_sector_pct,
                "long_term"
            )
        )
        
        # Allocate short-term
        allocations.extend(
            await self._allocate_stocks(
                short_term_recs,
                short_term_amount,
                max_single_stock_pct,
                max_single_sector_pct,
                "short_term"
            )
        )
        
        # Calculate diversification score
        diversification_score = self._calculate_diversification_score(allocations)
        
        # Monthly SIP suggestion
        monthly_sip_suggestion = None
        if monthly_sip:
            monthly_sip_suggestion = self._generate_sip_suggestion(
                monthly_sip,
                allocations,
                risk_profile
            )
        
        total_allocated = sum(a["suggested_amount"] for a in allocations)
        
        return {
            "long_term_allocation_pct": ratios["long_term"],
            "short_term_allocation_pct": ratios["short_term"],
            "long_term_amount": round(long_term_amount, 2),
            "short_term_amount": round(short_term_amount, 2),
            "reserve_amount": round(reserve_amount, 2),
            "allocations": allocations,
            "risk_profile": risk_profile,
            "diversification_score": diversification_score,
            "total_allocated": round(total_allocated, 2),
            "monthly_sip_suggestion": monthly_sip_suggestion
        }
    
    async def _allocate_stocks(self,
                              recommendations: List,
                              available_amount: float,
                              max_single_stock_pct: float,
                              max_single_sector_pct: float,
                              rec_type: str) -> List[Dict]:
        """
        Allocate capital across recommended stocks with diversification constraints.
        """
        allocations = []
        sector_allocation = {}
        remaining_amount = available_amount
        
        # Calculate total score for weighted allocation
        total_score = sum(rec.score for rec in recommendations)
        
        for rec in recommendations:
            # Get stock details
            stock = self.db.query(models.Stock).filter(
                models.Stock.symbol == rec.stock_symbol
            ).first()
            
            if not stock:
                continue
            
            # Get current price
            latest_price = self.db.query(models.PriceHistory).filter(
                models.PriceHistory.stock_symbol == rec.stock_symbol
            ).order_by(models.PriceHistory.date.desc()).first()
            
            if not latest_price:
                continue
            
            current_price = latest_price.close
            
            # Calculate weighted allocation
            weight = rec.score / total_score
            suggested_amount = available_amount * weight
            
            # Apply max single stock constraint
            max_stock_amount = available_amount * (max_single_stock_pct / 100)
            suggested_amount = min(suggested_amount, max_stock_amount)
            
            # Apply max sector constraint
            sector = stock.sector or "Unknown"
            current_sector_allocation = sector_allocation.get(sector, 0)
            max_sector_amount = available_amount * (max_single_sector_pct / 100)
            
            if current_sector_allocation + suggested_amount > max_sector_amount:
                suggested_amount = max(0, max_sector_amount - current_sector_allocation)
            
            if suggested_amount < current_price:  # Can't buy even 1 share
                continue
            
            # Calculate quantity (whole shares only)
            quantity = int(suggested_amount / current_price)
            actual_amount = quantity * current_price
            
            sector_allocation[sector] = sector_allocation.get(sector, 0) + actual_amount
            remaining_amount -= actual_amount
            
            allocations.append({
                "stock_symbol": rec.stock_symbol,
                "stock_name": stock.name,
                "recommendation_type": rec_type,
                "score": rec.score,
                "suggested_amount": round(actual_amount, 2),
                "suggested_quantity": quantity,
                "percentage_of_capital": round((actual_amount / available_amount) * 100, 2),
                "entry_price": rec.entry_price or current_price,
                "target_price": rec.target_price,
                "stop_loss": rec.stop_loss,
                "holding_duration": rec.holding_duration,
                "expected_return_pct": rec.expected_return,
                "reasoning": rec.reasoning
            })
        
        return allocations
    
    def _calculate_diversification_score(self, allocations: List[Dict]) -> float:
        """
        Calculate diversification score (0-100) based on:
        - Number of stocks
        - Sector distribution
        - Allocation concentration
        """
        if not allocations:
            return 0.0
        
        # Factor 1: Number of stocks (max 10 stocks = 40 points)
        num_stocks = len(allocations)
        stock_score = min(num_stocks * 4, 40)
        
        # Factor 2: Sector diversity (max 40 points)
        sectors = {}
        total_amount = sum(a["suggested_amount"] for a in allocations)
        
        for allocation in allocations:
            stock = self.db.query(models.Stock).filter(
                models.Stock.symbol == allocation["stock_symbol"]
            ).first()
            sector = stock.sector if stock else "Unknown"
            sectors[sector] = sectors.get(sector, 0) + allocation["suggested_amount"]
        
        num_sectors = len(sectors)
        sector_score = min(num_sectors * 8, 40)
        
        # Factor 3: Allocation evenness (max 20 points)
        # Lower Gini coefficient = more even distribution = higher score
        amounts = [a["suggested_amount"] for a in allocations]
        amounts.sort()
        n = len(amounts)
        
        if total_amount > 0:
            gini_numerator = sum((i + 1) * amount for i, amount in enumerate(amounts))
            gini = (2 * gini_numerator) / (n * total_amount) - (n + 1) / n
            evenness_score = (1 - gini) * 20
        else:
            evenness_score = 0
        
        total_score = stock_score + sector_score + evenness_score
        return round(min(total_score, 100), 2)
    
    def _generate_sip_suggestion(self,
                                monthly_sip: float,
                                allocations: List[Dict],
                                risk_profile: str) -> Dict:
        """
        Generate monthly SIP allocation suggestion.
        """
        # Allocate SIP proportionally to existing allocations
        total_allocated = sum(a["suggested_amount"] for a in allocations)
        
        sip_allocations = []
        for allocation in allocations:
            if allocation["recommendation_type"] == "long_term":  # SIP only for long-term
                weight = allocation["suggested_amount"] / total_allocated
                sip_amount = monthly_sip * weight
                
                if sip_amount >= allocation["entry_price"]:
                    sip_allocations.append({
                        "stock_symbol": allocation["stock_symbol"],
                        "stock_name": allocation["stock_name"],
                        "monthly_amount": round(sip_amount, 2)
                    })
        
        return {
            "total_monthly_sip": monthly_sip,
            "allocations": sip_allocations,
            "suggestion": f"Invest ₹{monthly_sip:,.2f} monthly across {len(sip_allocations)} stocks for long-term wealth creation."
        }
