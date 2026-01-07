"""
Data schemas for unified data format.
"""

from dataclasses import dataclass, field
from typing import Optional, List
from datetime import date
import pandas as pd


@dataclass
class StockInfo:
    """Stock basic information."""
    code: str
    name: str
    market: str  # 'SH', 'SZ', 'HK', 'US'
    industry: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> "StockInfo":
        return cls(
            code=data.get("code", ""),
            name=data.get("name", ""),
            market=data.get("market", ""),
            industry=data.get("industry"),
        )


@dataclass
class FinancialData:
    """Financial data for a single period."""
    code: str
    report_date: date
    
    # Profitability
    revenue: Optional[float] = None
    net_profit: Optional[float] = None
    roe: Optional[float] = None  # Return on Equity (%)
    
    # Solvency
    total_assets: Optional[float] = None
    total_liabilities: Optional[float] = None
    debt_ratio: Optional[float] = None  # Total Liabilities / Total Assets (%)
    
    # Cash Flow
    operating_cash_flow: Optional[float] = None
    
    # Valuation
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    
    @property
    def is_operating_cash_flow_positive(self) -> bool:
        """Check if operating cash flow is positive."""
        return self.operating_cash_flow is not None and self.operating_cash_flow > 0
    
    @classmethod
    def from_dataframe_row(cls, row: pd.Series, code: str) -> "FinancialData":
        """Convert a DataFrame row to FinancialData."""
        return cls(
            code=code,
            report_date=row.get("report_date", date.today()),
            revenue=row.get("revenue"),
            net_profit=row.get("net_profit"),
            roe=row.get("roe"),
            total_assets=row.get("total_assets"),
            total_liabilities=row.get("total_liabilities"),
            debt_ratio=row.get("debt_ratio"),
            operating_cash_flow=row.get("operating_cash_flow"),
            pe_ratio=row.get("pe_ratio"),
            pb_ratio=row.get("pb_ratio"),
        )


@dataclass
class StockAnalysisResult:
    """Result of stock analysis."""
    stock: StockInfo
    financials: List[FinancialData] = field(default_factory=list)
    
    # Calculated indicators
    avg_roe_5y: Optional[float] = None
    profit_cagr_5y: Optional[float] = None
    current_debt_ratio: Optional[float] = None
    is_cash_flow_positive: bool = False
    
    # Valuation
    pe_percentile: Optional[float] = None  # Current PE in historical percentile
    pb_percentile: Optional[float] = None  # Current PB in historical percentile
    dcf_value: Optional[float] = None  # Intrinsic value from DCF
    
    @property
    def is_undervalued(self) -> bool:
        """Check if stock is potentially undervalued."""
        if self.pe_percentile is not None and self.pe_percentile < 30:
            return True
        if self.pb_percentile is not None and self.pb_percentile < 30:
            return True
        return False
