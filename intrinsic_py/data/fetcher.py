"""
AKShare data fetcher wrapper.
"""

from typing import List, Optional
from datetime import date
import pandas as pd

try:
    import akshare as ak
except ImportError:
    ak = None

from intrinsic_py.data.cache import cached, DataCache
from intrinsic_py.data.schemas import StockInfo, FinancialData


class StockDataFetcher:
    """
    Wrapper for AKShare API calls.
    Provides unified interface for fetching stock data.
    """
    
    def __init__(self, cache: Optional[DataCache] = None):
        if ak is None:
            raise ImportError(
                "akshare is required. Install it with: pip install akshare"
            )
        self.cache = cache or DataCache()
    
    @cached(expire_days=1)
    def get_stock_list(self, market: str = "A") -> List[StockInfo]:
        """
        Get list of stocks.
        
        Args:
            market: Market type ('A' for A-shares, 'HK' for Hong Kong, 'US' for US)
        
        Returns:
            List of StockInfo objects
        """
        stocks = []
        
        if market == "A":
            # A-shares stock list
            df = ak.stock_info_a_code_name()
            for _, row in df.iterrows():
                code = str(row["code"])
                market_prefix = "SH" if code.startswith(("6", "9")) else "SZ"
                stocks.append(StockInfo(
                    code=code,
                    name=row["name"],
                    market=market_prefix,
                ))
        elif market == "HK":
            # Hong Kong stocks
            df = ak.stock_hk_spot_em()
            for _, row in df.iterrows():
                stocks.append(StockInfo(
                    code=str(row["代码"]),
                    name=row["名称"],
                    market="HK",
                ))
        
        return stocks
    
    @cached(expire_days=7)
    def get_financial_data(
        self, 
        code: str, 
        years: int = 5
    ) -> List[FinancialData]:
        """
        Get financial data for a stock.
        
        Args:
            code: Stock code
            years: Number of years of data to fetch
        
        Returns:
            List of FinancialData objects, sorted by date descending
        """
        financials = []
        
        try:
            # Get financial indicators
            df_indicator = ak.stock_financial_analysis_indicator(symbol=code)
            
            if df_indicator is not None and not df_indicator.empty:
                # Take latest N years (4 reports per year)
                df_indicator = df_indicator.head(years * 4)
                
                for _, row in df_indicator.iterrows():
                    report_date_str = str(row.get("日期", ""))
                    try:
                        report_date = date.fromisoformat(report_date_str[:10])
                    except (ValueError, TypeError):
                        report_date = date.today()
                    
                    financials.append(FinancialData(
                        code=code,
                        report_date=report_date,
                        roe=self._safe_float(row.get("净资产收益率(%)")),
                        debt_ratio=self._safe_float(row.get("资产负债率(%)")),
                    ))
        except Exception:
            # Return empty list if data fetching fails
            pass
        
        return financials
    
    @cached(expire_days=1)
    def get_realtime_quote(self, code: str) -> Optional[dict]:
        """
        Get realtime quote for a stock.
        
        Returns:
            Dict with price, pe, pb, etc.
        """
        try:
            df = ak.stock_individual_info_em(symbol=code)
            if df is not None and not df.empty:
                info = dict(zip(df["item"], df["value"]))
                return {
                    "price": self._safe_float(info.get("最新价")),
                    "pe": self._safe_float(info.get("市盈率-动态")),
                    "pb": self._safe_float(info.get("市净率")),
                    "total_value": self._safe_float(info.get("总市值")),
                }
        except Exception:
            pass
        return None
    
    @cached(expire_days=30)
    def get_historical_valuation(
        self, 
        code: str, 
        years: int = 5
    ) -> pd.DataFrame:
        """
        Get historical PE/PB data.
        
        Returns:
            DataFrame with date, pe, pb columns
        """
        try:
            df = ak.stock_a_lg_indicator(symbol=code)
            if df is not None and not df.empty:
                return df[["trade_date", "pe", "pb"]].tail(years * 250)
        except Exception:
            pass
        return pd.DataFrame()
    
    @staticmethod
    def _safe_float(value) -> Optional[float]:
        """Safely convert value to float."""
        if value is None:
            return None
        try:
            result = float(value)
            return result if pd.notna(result) else None
        except (ValueError, TypeError):
            return None
