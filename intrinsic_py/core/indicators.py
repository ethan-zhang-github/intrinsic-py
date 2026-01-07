"""
Financial indicators calculation module.
"""

from typing import List, Optional
import numpy as np
from intrinsic_py.data.schemas import FinancialData


def calculate_average_roe(
    financials: List[FinancialData], 
    years: int = 5
) -> Optional[float]:
    """
    Calculate average ROE over specified years.
    
    Args:
        financials: List of FinancialData sorted by date descending
        years: Number of years to average
    
    Returns:
        Average ROE as percentage, or None if insufficient data
    """
    # Get annual reports only (Q4 or full year)
    annual_roe = []
    seen_years = set()
    
    for f in financials:
        year = f.report_date.year
        if year not in seen_years and f.roe is not None:
            annual_roe.append(f.roe)
            seen_years.add(year)
        
        if len(annual_roe) >= years:
            break
    
    if len(annual_roe) < 2:  # Need at least 2 years
        return None
    
    return np.mean(annual_roe)


def calculate_cagr(
    values: List[float], 
    years: Optional[int] = None
) -> Optional[float]:
    """
    Calculate Compound Annual Growth Rate (CAGR).
    
    Args:
        values: List of values from oldest to newest
        years: Number of years (if None, calculated from len(values) - 1)
    
    Returns:
        CAGR as percentage, or None if calculation not possible
    
    Formula:
        CAGR = (End Value / Start Value) ^ (1 / years) - 1
    """
    if len(values) < 2:
        return None
    
    start_value = values[0]
    end_value = values[-1]
    
    if start_value <= 0 or end_value <= 0:
        return None
    
    n_years = years if years else len(values) - 1
    if n_years <= 0:
        return None
    
    cagr = (end_value / start_value) ** (1 / n_years) - 1
    return cagr * 100  # Return as percentage


def calculate_profit_cagr(
    financials: List[FinancialData], 
    years: int = 5
) -> Optional[float]:
    """
    Calculate net profit CAGR.
    
    Args:
        financials: List of FinancialData sorted by date descending
        years: Number of years
    
    Returns:
        Profit CAGR as percentage
    """
    profits = []
    seen_years = set()
    
    for f in financials:
        year = f.report_date.year
        if year not in seen_years and f.net_profit is not None:
            profits.append(f.net_profit)
            seen_years.add(year)
        
        if len(profits) >= years:
            break
    
    if len(profits) < 2:
        return None
    
    # Reverse to get oldest to newest
    return calculate_cagr(list(reversed(profits)))


def get_latest_debt_ratio(
    financials: List[FinancialData]
) -> Optional[float]:
    """
    Get the latest debt ratio (Asset-Liability Ratio).
    
    Args:
        financials: List of FinancialData sorted by date descending
    
    Returns:
        Debt ratio as percentage
    """
    for f in financials:
        if f.debt_ratio is not None:
            return f.debt_ratio
    return None


def is_operating_cash_flow_positive(
    financials: List[FinancialData],
    consecutive_years: int = 3
) -> bool:
    """
    Check if operating cash flow has been positive for consecutive years.
    
    Args:
        financials: List of FinancialData sorted by date descending
        consecutive_years: Number of years to check
    
    Returns:
        True if cash flow has been positive for all specified years
    """
    seen_years = set()
    positive_count = 0
    
    for f in financials:
        year = f.report_date.year
        if year not in seen_years and f.operating_cash_flow is not None:
            if f.operating_cash_flow > 0:
                positive_count += 1
            else:
                return False  # Found a year with negative cash flow
            seen_years.add(year)
        
        if positive_count >= consecutive_years:
            return True
    
    return positive_count >= consecutive_years


def calculate_revenue_growth_rate(
    financials: List[FinancialData]
) -> Optional[float]:
    """
    Calculate year-over-year revenue growth rate.
    
    Returns:
        Growth rate as percentage
    """
    revenues = []
    seen_years = set()
    
    for f in financials:
        year = f.report_date.year
        if year not in seen_years and f.revenue is not None:
            revenues.append((year, f.revenue))
            seen_years.add(year)
        
        if len(revenues) >= 2:
            break
    
    if len(revenues) < 2:
        return None
    
    # revenues[0] is latest, revenues[1] is previous year
    current = revenues[0][1]
    previous = revenues[1][1]
    
    if previous == 0:
        return None
    
    return ((current - previous) / previous) * 100
