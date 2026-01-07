"""
PE/PB Band valuation model.
Evaluates stock valuation based on historical PE/PB percentiles.
"""

from dataclasses import dataclass
from typing import Optional, List, Tuple
from enum import Enum
import numpy as np
import pandas as pd


class ValuationLevel(Enum):
    """Valuation level based on historical percentile."""
    EXTREMELY_UNDERVALUED = "极度低估"  # < 10%
    UNDERVALUED = "低估"                 # 10% - 30%
    REASONABLE = "合理"                  # 30% - 70%
    OVERVALUED = "高估"                  # 70% - 90%
    EXTREMELY_OVERVALUED = "极度高估"   # > 90%


@dataclass
class PEPBBandResult:
    """Result of PE/PB Band analysis."""
    current_pe: Optional[float]
    current_pb: Optional[float]
    pe_percentile: Optional[float]  # 0-100
    pb_percentile: Optional[float]  # 0-100
    pe_level: Optional[ValuationLevel]
    pb_level: Optional[ValuationLevel]
    
    # Historical statistics
    pe_min: Optional[float] = None
    pe_max: Optional[float] = None
    pe_median: Optional[float] = None
    pb_min: Optional[float] = None
    pb_max: Optional[float] = None
    pb_median: Optional[float] = None


class PEPBBand:
    """
    PE/PB Band valuation model.
    
    Compares current PE/PB with historical data to determine
    if a stock is undervalued or overvalued.
    """
    
    @staticmethod
    def _get_percentile(value: float, historical_data: np.ndarray) -> float:
        """Calculate percentile of value in historical data."""
        return float(np.sum(historical_data <= value) / len(historical_data) * 100)
    
    @staticmethod
    def _get_level(percentile: Optional[float]) -> Optional[ValuationLevel]:
        """Determine valuation level from percentile."""
        if percentile is None:
            return None
        
        if percentile < 10:
            return ValuationLevel.EXTREMELY_UNDERVALUED
        elif percentile < 30:
            return ValuationLevel.UNDERVALUED
        elif percentile < 70:
            return ValuationLevel.REASONABLE
        elif percentile < 90:
            return ValuationLevel.OVERVALUED
        else:
            return ValuationLevel.EXTREMELY_OVERVALUED
    
    def analyze(
        self,
        historical_df: pd.DataFrame,
        current_pe: Optional[float] = None,
        current_pb: Optional[float] = None,
    ) -> PEPBBandResult:
        """
        Analyze stock valuation using PE/PB Band.
        
        Args:
            historical_df: DataFrame with 'pe' and 'pb' columns
            current_pe: Current PE ratio (if None, uses latest from df)
            current_pb: Current PB ratio (if None, uses latest from df)
        
        Returns:
            PEPBBandResult with percentile and level information
        """
        pe_data = historical_df["pe"].dropna().values if "pe" in historical_df else np.array([])
        pb_data = historical_df["pb"].dropna().values if "pb" in historical_df else np.array([])
        
        # Use provided values or get from latest data
        if current_pe is None and len(pe_data) > 0:
            current_pe = float(pe_data[-1])
        if current_pb is None and len(pb_data) > 0:
            current_pb = float(pb_data[-1])
        
        # Calculate percentiles
        pe_percentile = None
        pb_percentile = None
        
        if current_pe is not None and len(pe_data) > 0:
            pe_percentile = self._get_percentile(current_pe, pe_data)
        
        if current_pb is not None and len(pb_data) > 0:
            pb_percentile = self._get_percentile(current_pb, pb_data)
        
        return PEPBBandResult(
            current_pe=current_pe,
            current_pb=current_pb,
            pe_percentile=pe_percentile,
            pb_percentile=pb_percentile,
            pe_level=self._get_level(pe_percentile),
            pb_level=self._get_level(pb_percentile),
            pe_min=float(np.min(pe_data)) if len(pe_data) > 0 else None,
            pe_max=float(np.max(pe_data)) if len(pe_data) > 0 else None,
            pe_median=float(np.median(pe_data)) if len(pe_data) > 0 else None,
            pb_min=float(np.min(pb_data)) if len(pb_data) > 0 else None,
            pb_max=float(np.max(pb_data)) if len(pb_data) > 0 else None,
            pb_median=float(np.median(pb_data)) if len(pb_data) > 0 else None,
        )
    
    def get_target_price(
        self,
        historical_df: pd.DataFrame,
        current_price: float,
        current_pe: float,
        target_percentile: float = 50,
    ) -> Optional[float]:
        """
        Calculate target price based on target PE percentile.
        
        Args:
            historical_df: DataFrame with 'pe' column
            current_price: Current stock price
            current_pe: Current PE ratio
            target_percentile: Target PE percentile (0-100)
        
        Returns:
            Target price, or None if cannot calculate
        """
        if "pe" not in historical_df or current_pe is None or current_pe <= 0:
            return None
        
        pe_data = historical_df["pe"].dropna().values
        if len(pe_data) == 0:
            return None
        
        target_pe = float(np.percentile(pe_data, target_percentile))
        
        # Price / PE = EPS, so target_price = EPS * target_PE
        eps = current_price / current_pe
        return eps * target_pe
