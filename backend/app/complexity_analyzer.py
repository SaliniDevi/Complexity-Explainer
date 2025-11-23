"""
Complexity Analysis Service

This module provides functionality to analyze code complexity using multiple metrics.
"""

from dataclasses import dataclass
from typing import Literal
import re


@dataclass
class ComplexityMetrics:
    """Container for complexity metrics."""
    nesting_depth: int
    branch_count: int
    cyclomatic_complexity: int
    lines_of_code: int
    raw_score: float


class ComplexityAnalyzer:
    """Analyzes code complexity using multiple heuristic metrics."""
    
    # Weights for combining metrics into final score
    NESTING_WEIGHT = 0.3
    BRANCH_WEIGHT = 0.25
    CYCLOMATIC_WEIGHT = 0.25
    LOC_WEIGHT = 0.2
    
    def analyze(self, code: str, language: str) -> ComplexityMetrics:
        """
        Analyze code and return complexity metrics.
        
        Args:
            code: The source code to analyze
            language: Programming language of the code
            
        Returns:
            ComplexityMetrics containing all calculated metrics
        """
        normalized_code = self._normalize_code(code)
        
        nesting = self.calculate_nesting_depth(normalized_code)
        branches = self.calculate_branch_count(normalized_code)
        cyclomatic = self.calculate_cyclomatic_complexity(normalized_code)
        loc = self.calculate_lines_of_code(normalized_code)
        
        metrics = ComplexityMetrics(
            nesting_depth=nesting,
            branch_count=branches,
            cyclomatic_complexity=cyclomatic,
            lines_of_code=loc,
            raw_score=0.0
        )
        
        score = self.compute_score(metrics)
        metrics.raw_score = score
        
        return metrics
    
    def _normalize_code(self, code: str) -> str:
        """Remove comments and normalize whitespace."""
        # Remove single-line comments (// and #)
        code = re.sub(r'//.*?$', '', code, flags=re.MULTILINE)
        code = re.sub(r'#.*?$', '', code, flags=re.MULTILINE)
        
        # Remove multi-line comments (/* */ and """ """)
        code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
        code = re.sub(r'""".*?"""', '', code, flags=re.DOTALL)
        code = re.sub(r"'''.*?'''", '', code, flags=re.DOTALL)
        
        return code
    
    def calculate_nesting_depth(self, code: str) -> int:
        """
        Calculate maximum nesting depth based on braces and indentation.
        
        Args:
            code: Normalized source code
            
        Returns:
            Maximum nesting depth found
        """
        max_depth = 0
        current_depth = 0
        
        for char in code:
            if char in '{[(':
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char in '}])':
                current_depth = max(0, current_depth - 1)
        
        return max_depth
    
    def calculate_branch_count(self, code: str) -> int:
        """
        Count branching statements (if, else, elif, switch, case, ternary).
        
        Args:
            code: Normalized source code
            
        Returns:
            Total number of branches found
        """
        # Pattern for common branching keywords
        branch_patterns = [
            r'\bif\b',
            r'\belse\b',
            r'\belif\b',
            r'\belse if\b',
            r'\bswitch\b',
            r'\bcase\b',
            r'\bcatch\b',
            r'\?\s*.*?\s*:',  # Ternary operator
        ]
        
        count = 0
        for pattern in branch_patterns:
            count += len(re.findall(pattern, code))
        
        return count
    
    def calculate_cyclomatic_complexity(self, code: str) -> int:
        """
        Calculate approximate cyclomatic complexity.
        
        Simplified formula: 1 + number of decision points
        Decision points include: if, while, for, case, catch, &&, ||
        
        Args:
            code: Normalized source code
            
        Returns:
            Approximate cyclomatic complexity
        """
        decision_patterns = [
            r'\bif\b',
            r'\bwhile\b',
            r'\bfor\b',
            r'\bcase\b',
            r'\bcatch\b',
            r'&&',
            r'\|\|',
        ]
        
        decision_count = 0
        for pattern in decision_patterns:
            decision_count += len(re.findall(pattern, code))
        
        return 1 + decision_count
    
    def calculate_lines_of_code(self, code: str) -> int:
        """
        Count non-empty, non-comment lines of code.
        
        Args:
            code: Normalized source code (comments already removed)
            
        Returns:
            Number of lines of code
        """
        lines = code.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        return len(non_empty_lines)
    
    def compute_score(self, metrics: ComplexityMetrics) -> int:
        """
        Combine metrics into a final complexity score (0-100).
        
        Uses weighted combination of normalized metrics:
        - Nesting depth: normalized by dividing by 10 (max expected ~10)
        - Branch count: normalized by dividing by 20 (max expected ~20)
        - Cyclomatic complexity: normalized by dividing by 30 (max expected ~30)
        - Lines of code: normalized by dividing by 500 (max expected ~500)
        
        Args:
            metrics: ComplexityMetrics object with calculated values
            
        Returns:
            Integer score between 0 and 100
        """
        # Normalize each metric to 0-1 range
        nesting_norm = min(metrics.nesting_depth / 10.0, 1.0)
        branch_norm = min(metrics.branch_count / 20.0, 1.0)
        cyclomatic_norm = min(metrics.cyclomatic_complexity / 30.0, 1.0)
        loc_norm = min(metrics.lines_of_code / 500.0, 1.0)
        
        # Weighted combination
        raw_score = (
            nesting_norm * self.NESTING_WEIGHT +
            branch_norm * self.BRANCH_WEIGHT +
            cyclomatic_norm * self.CYCLOMATIC_WEIGHT +
            loc_norm * self.LOC_WEIGHT
        )
        
        # Scale to 0-100 and ensure bounds
        final_score = int(raw_score * 100)
        return max(0, min(100, final_score))


def classify_risk(score: int) -> Literal["Low", "Medium", "High"]:
    """
    Classify risk level based on complexity score.
    
    Risk mapping:
    - 0-33: Low
    - 34-66: Medium
    - 67-100: High
    
    Args:
        score: Complexity score (0-100)
        
    Returns:
        Risk level as "Low", "Medium", or "High"
        
    Raises:
        ValueError: If score is outside the valid range [0, 100]
    """
    if not 0 <= score <= 100:
        raise ValueError(f"Score must be between 0 and 100, got {score}")
    
    if score <= 33:
        return "Low"
    elif score <= 66:
        return "Medium"
    else:
        return "High"