"""
Helper utility functions.
"""

from typing import Optional


def format_number(
    value: Optional[float], 
    decimals: int = 2,
    scale: str = "auto"
) -> str:
    """
    Format a number for display.
    
    Args:
        value: Number to format
        decimals: Number of decimal places
        scale: 'auto', 'wan' (万), 'yi' (亿), or 'none'
    
    Returns:
        Formatted string
    """
    if value is None:
        return "-"
    
    if scale == "none":
        return f"{value:,.{decimals}f}"
    
    abs_value = abs(value)
    
    if scale == "auto":
        if abs_value >= 1e8:
            scale = "yi"
        elif abs_value >= 1e4:
            scale = "wan"
        else:
            scale = "none"
    
    if scale == "yi":
        return f"{value / 1e8:,.{decimals}f}亿"
    elif scale == "wan":
        return f"{value / 1e4:,.{decimals}f}万"
    else:
        return f"{value:,.{decimals}f}"


def format_percentage(
    value: Optional[float], 
    decimals: int = 2
) -> str:
    """
    Format a percentage for display.
    
    Args:
        value: Percentage value (e.g., 15.5 for 15.5%)
        decimals: Number of decimal places
    
    Returns:
        Formatted string with % suffix
    """
    if value is None:
        return "-"
    return f"{value:.{decimals}f}%"


def safe_divide(
    numerator: Optional[float], 
    denominator: Optional[float]
) -> Optional[float]:
    """
    Safely divide two numbers.
    
    Returns None if denominator is 0 or None, or if numerator is None.
    """
    if numerator is None or denominator is None:
        return None
    if denominator == 0:
        return None
    return numerator / denominator
