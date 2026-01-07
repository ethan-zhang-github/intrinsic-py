"""
Base strategy class for stock screening.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from dataclasses import dataclass

from intrinsic_py.data.schemas import StockInfo, StockAnalysisResult


@dataclass
class ScreeningResult:
    """Result of strategy screening."""
    passed: List[StockAnalysisResult]
    failed: List[StockAnalysisResult]
    
    @property
    def pass_rate(self) -> float:
        """Calculate pass rate."""
        total = len(self.passed) + len(self.failed)
        if total == 0:
            return 0.0
        return len(self.passed) / total * 100


class BaseStrategy(ABC):
    """
    Abstract base class for stock screening strategies.
    
    Subclasses should implement the `passes` method to define
    their specific screening criteria.
    """
    
    name: str = "BaseStrategy"
    description: str = "Base strategy class"
    
    @abstractmethod
    def passes(self, stock: StockAnalysisResult) -> bool:
        """
        Check if a stock passes the strategy criteria.
        
        Args:
            stock: StockAnalysisResult with analysis data
        
        Returns:
            True if stock passes, False otherwise
        """
        pass
    
    def screen(
        self, 
        stocks: List[StockAnalysisResult]
    ) -> ScreeningResult:
        """
        Screen a list of stocks using this strategy.
        
        Args:
            stocks: List of StockAnalysisResult to screen
        
        Returns:
            ScreeningResult with passed and failed stocks
        """
        passed = []
        failed = []
        
        for stock in stocks:
            if self.passes(stock):
                passed.append(stock)
            else:
                failed.append(stock)
        
        return ScreeningResult(passed=passed, failed=failed)
    
    def __repr__(self) -> str:
        return f"{self.name}: {self.description}"
