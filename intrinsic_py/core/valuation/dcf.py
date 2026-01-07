"""
Discounted Cash Flow (DCF) valuation model.
Calculates intrinsic value based on projected future cash flows.
"""

from dataclasses import dataclass
from typing import Optional, List
import numpy as np


@dataclass
class DCFResult:
    """Result of DCF valuation."""
    intrinsic_value: float  # Total intrinsic value
    intrinsic_value_per_share: Optional[float]  # Per share value
    
    # Model parameters
    discount_rate: float
    terminal_growth_rate: float
    projection_years: int
    
    # Breakdown
    present_value_of_fcf: float  # PV of projected cash flows
    terminal_value: float  # Terminal value (perpetuity)
    present_value_of_terminal: float  # PV of terminal value
    
    # Projected values
    projected_fcf: List[float]  # Projected FCF for each year


class DCFValuation:
    """
    Discounted Cash Flow valuation model.
    
    Uses free cash flow projections to calculate intrinsic value.
    
    Formula:
        Intrinsic Value = Sum(FCF_t / (1 + r)^t) + Terminal Value / (1 + r)^n
        
        where:
        - FCF_t = Free Cash Flow in year t
        - r = Discount rate (WACC)
        - Terminal Value = FCF_n * (1 + g) / (r - g)
        - g = Terminal growth rate
    """
    
    def __init__(
        self,
        discount_rate: float = 0.10,  # 10% default discount rate
        terminal_growth_rate: float = 0.03,  # 3% perpetual growth
        projection_years: int = 10,
    ):
        """
        Initialize DCF model.
        
        Args:
            discount_rate: Discount rate (WACC), e.g., 0.10 for 10%
            terminal_growth_rate: Perpetual growth rate, e.g., 0.03 for 3%
            projection_years: Number of years to project
        """
        if terminal_growth_rate >= discount_rate:
            raise ValueError(
                "Terminal growth rate must be less than discount rate"
            )
        
        self.discount_rate = discount_rate
        self.terminal_growth_rate = terminal_growth_rate
        self.projection_years = projection_years
    
    def calculate(
        self,
        current_fcf: float,
        growth_rates: Optional[List[float]] = None,
        shares_outstanding: Optional[float] = None,
    ) -> DCFResult:
        """
        Calculate intrinsic value using DCF model.
        
        Args:
            current_fcf: Current year's Free Cash Flow
            growth_rates: List of growth rates for each projection year.
                         If None, uses a linear decay from 15% to terminal rate.
            shares_outstanding: Number of shares (for per-share value)
        
        Returns:
            DCFResult with intrinsic value and breakdown
        """
        # Generate growth rates if not provided
        if growth_rates is None:
            growth_rates = self._generate_growth_rates()
        
        # Ensure we have enough growth rates
        if len(growth_rates) < self.projection_years:
            growth_rates = growth_rates + [
                self.terminal_growth_rate
            ] * (self.projection_years - len(growth_rates))
        
        # Project FCF for each year
        projected_fcf = []
        fcf = current_fcf
        
        for i in range(self.projection_years):
            fcf = fcf * (1 + growth_rates[i])
            projected_fcf.append(fcf)
        
        # Calculate present value of projected FCF
        pv_of_fcf = 0.0
        for i, fcf in enumerate(projected_fcf):
            pv_of_fcf += fcf / ((1 + self.discount_rate) ** (i + 1))
        
        # Calculate terminal value (Gordon Growth Model)
        final_fcf = projected_fcf[-1]
        terminal_value = (
            final_fcf * (1 + self.terminal_growth_rate) / 
            (self.discount_rate - self.terminal_growth_rate)
        )
        
        # Present value of terminal value
        pv_of_terminal = terminal_value / (
            (1 + self.discount_rate) ** self.projection_years
        )
        
        # Total intrinsic value
        intrinsic_value = pv_of_fcf + pv_of_terminal
        
        # Per share value
        per_share = None
        if shares_outstanding and shares_outstanding > 0:
            per_share = intrinsic_value / shares_outstanding
        
        return DCFResult(
            intrinsic_value=intrinsic_value,
            intrinsic_value_per_share=per_share,
            discount_rate=self.discount_rate,
            terminal_growth_rate=self.terminal_growth_rate,
            projection_years=self.projection_years,
            present_value_of_fcf=pv_of_fcf,
            terminal_value=terminal_value,
            present_value_of_terminal=pv_of_terminal,
            projected_fcf=projected_fcf,
        )
    
    def _generate_growth_rates(self) -> List[float]:
        """
        Generate default growth rates with linear decay.
        Starts at 15% and linearly decays to terminal growth rate.
        """
        initial_growth = 0.15
        rates = np.linspace(
            initial_growth, 
            self.terminal_growth_rate, 
            self.projection_years
        )
        return rates.tolist()
    
    def sensitivity_analysis(
        self,
        current_fcf: float,
        discount_rates: List[float],
        terminal_rates: List[float],
        shares_outstanding: Optional[float] = None,
    ) -> List[List[float]]:
        """
        Perform sensitivity analysis on discount rate and terminal growth rate.
        
        Args:
            current_fcf: Current FCF
            discount_rates: List of discount rates to test
            terminal_rates: List of terminal growth rates to test
            shares_outstanding: Number of shares
        
        Returns:
            2D list of intrinsic values per share (or total if no shares given)
        """
        results = []
        
        for dr in discount_rates:
            row = []
            for tg in terminal_rates:
                if tg >= dr:
                    row.append(float('inf'))
                    continue
                
                model = DCFValuation(
                    discount_rate=dr,
                    terminal_growth_rate=tg,
                    projection_years=self.projection_years,
                )
                result = model.calculate(current_fcf, shares_outstanding=shares_outstanding)
                value = result.intrinsic_value_per_share or result.intrinsic_value
                row.append(value)
            results.append(row)
        
        return results
