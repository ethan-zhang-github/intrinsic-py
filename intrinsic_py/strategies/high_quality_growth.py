"""
High Quality Growth Strategy.

Screens for stocks with:
- High ROE (> 15%)
- Low debt ratio (< 50%)
- Positive operating cash flow
"""

from typing import Optional
from intrinsic_py.strategies.base import BaseStrategy
from intrinsic_py.data.schemas import StockAnalysisResult


class HighQualityGrowthStrategy(BaseStrategy):
    """
    High quality growth stock screening strategy.
    
    Criteria:
    - 5-year average ROE > threshold (default 15%)
    - Debt ratio < threshold (default 50%)
    - Operating cash flow is positive
    - Optional: Profit CAGR > threshold
    """
    
    name = "HighQualityGrowthStrategy"
    description = "高质量成长策略：ROE > 15%, 负债率 < 50%, 经营现金流为正"
    
    def __init__(
        self,
        min_roe: float = 15.0,
        max_debt_ratio: float = 50.0,
        require_positive_cash_flow: bool = True,
        min_profit_cagr: Optional[float] = None,
    ):
        """
        Initialize strategy with thresholds.
        
        Args:
            min_roe: Minimum 5-year average ROE (%)
            max_debt_ratio: Maximum debt ratio (%)
            require_positive_cash_flow: Whether to require positive cash flow
            min_profit_cagr: Minimum profit CAGR (%), optional
        """
        self.min_roe = min_roe
        self.max_debt_ratio = max_debt_ratio
        self.require_positive_cash_flow = require_positive_cash_flow
        self.min_profit_cagr = min_profit_cagr
    
    def passes(self, stock: StockAnalysisResult) -> bool:
        """
        Check if stock passes high quality growth criteria.
        
        Args:
            stock: StockAnalysisResult with analysis data
        
        Returns:
            True if all criteria are met
        """
        # Check ROE
        if stock.avg_roe_5y is None or stock.avg_roe_5y < self.min_roe:
            return False
        
        # Check debt ratio
        if stock.current_debt_ratio is None or stock.current_debt_ratio > self.max_debt_ratio:
            return False
        
        # Check cash flow
        if self.require_positive_cash_flow and not stock.is_cash_flow_positive:
            return False
        
        # Check profit CAGR (optional)
        if self.min_profit_cagr is not None:
            if stock.profit_cagr_5y is None or stock.profit_cagr_5y < self.min_profit_cagr:
                return False
        
        return True
    
    def get_criteria_description(self) -> str:
        """Get human-readable description of criteria."""
        criteria = [
            f"5年平均ROE > {self.min_roe}%",
            f"资产负债率 < {self.max_debt_ratio}%",
        ]
        
        if self.require_positive_cash_flow:
            criteria.append("经营性现金流为正")
        
        if self.min_profit_cagr is not None:
            criteria.append(f"净利润CAGR > {self.min_profit_cagr}%")
        
        return " + ".join(criteria)
