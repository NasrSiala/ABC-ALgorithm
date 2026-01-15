"""
Utility Functions for ABC Algorithm Project
Logging, serialization, statistics, and metrics
"""

import numpy as np
from typing import List, Dict, Any, Optional, Tuple, Union
import json
import csv
import logging
import sys
from pathlib import Path
from datetime import datetime
from scipy import stats
from dataclasses import dataclass


def setup_logging(level: int = logging.INFO,
                  log_file: Optional[str] = None,
                  json_format: bool = False) -> logging.Logger:
    """Configure structured logging"""
    logger = logging.getLogger()
    logger.setLevel(level)
    
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        
    if json_format:
        formatter = JsonFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
    return logger


class JsonFormatter(logging.Formatter):
    """JSON-structured log formatter"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
            
        if hasattr(record, 'extra_data'):
            log_entry.update(record.extra_data)
            
        return json.dumps(log_entry)


@dataclass
class StatisticalResult:
    """Container for statistical analysis results"""
    mean: float
    std: float
    min: float
    max: float
    median: float
    q1: float
    q3: float
    ci_lower: float
    ci_upper: float
    n: int
    
    def to_dict(self) -> Dict[str, float]:
        return {
            "mean": self.mean,
            "std": self.std,
            "min": self.min,
            "max": self.max,
            "median": self.median,
            "q1": self.q1,
            "q3": self.q3,
            "ci_lower": self.ci_lower,
            "ci_upper": self.ci_upper,
            "n": self.n
        }


def calculate_statistics(data: List[float], 
                        confidence: float = 0.95) -> StatisticalResult:
    """Calculate comprehensive statistics for a dataset"""
    arr = np.array(data)
    n = len(arr)
    
    mean = float(np.mean(arr))
    std = float(np.std(arr, ddof=1)) if n > 1 else 0.0
    
    se = std / np.sqrt(n) if n > 0 else 0.0
    t_val = stats.t.ppf((1 + confidence) / 2, n - 1) if n > 1 else 0.0
    margin = t_val * se
    
    return StatisticalResult(
        mean=mean,
        std=std,
        min=float(np.min(arr)),
        max=float(np.max(arr)),
        median=float(np.median(arr)),
        q1=float(np.percentile(arr, 25)),
        q3=float(np.percentile(arr, 75)),
        ci_lower=mean - margin,
        ci_upper=mean + margin,
        n=n
    )


def paired_t_test(data1: List[float], data2: List[float]) -> Tuple[float, float]:
    """Perform paired t-test between two datasets"""
    if len(data1) != len(data2):
        raise ValueError("Datasets must have equal length for paired t-test")
        
    t_stat, p_value = stats.ttest_rel(data1, data2)
    return float(t_stat), float(p_value)


def independent_t_test(data1: List[float], data2: List[float]) -> Tuple[float, float]:
    """Perform independent samples t-test"""
    t_stat, p_value = stats.ttest_ind(data1, data2)
    return float(t_stat), float(p_value)


def levene_test(data1: List[float], data2: List[float]) -> Tuple[float, float]:
    """Perform Levene's test for variance homogeneity"""
    stat, p_value = stats.levene(data1, data2)
    return float(stat), float(p_value)


def cohens_d(data1: List[float], data2: List[float]) -> float:
    """Calculate Cohen's d effect size"""
    n1, n2 = len(data1), len(data2)
    var1, var2 = np.var(data1, ddof=1), np.var(data2, ddof=1)
    
    pooled_std = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
    
    if pooled_std == 0:
        return 0.0
        
    return float((np.mean(data1) - np.mean(data2)) / pooled_std)


def wilcoxon_test(data1: List[float], data2: List[float]) -> Tuple[float, float]:
    """Perform Wilcoxon signed-rank test (non-parametric alternative to paired t-test)"""
    stat, p_value = stats.wilcoxon(data1, data2)
    return float(stat), float(p_value)


def mann_whitney_test(data1: List[float], data2: List[float]) -> Tuple[float, float]:
    """Perform Mann-Whitney U test (non-parametric alternative to independent t-test)"""
    stat, p_value = stats.mannwhitneyu(data1, data2, alternative='two-sided')
    return float(stat), float(p_value)


@dataclass
class ComparisonResult:
    """Result of statistical comparison between two groups"""
    group1_stats: StatisticalResult
    group2_stats: StatisticalResult
    t_statistic: float
    p_value: float
    cohens_d: float
    levene_stat: float
    levene_p: float
    significant: bool
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "group1_stats": self.group1_stats.to_dict(),
            "group2_stats": self.group2_stats.to_dict(),
            "t_statistic": self.t_statistic,
            "p_value": self.p_value,
            "cohens_d": self.cohens_d,
            "levene_stat": self.levene_stat,
            "levene_p": self.levene_p,
            "significant": self.significant
        }


def compare_groups(data1: List[float], data2: List[float],
                  alpha: float = 0.05) -> ComparisonResult:
    """Comprehensive statistical comparison between two groups"""
    stats1 = calculate_statistics(data1)
    stats2 = calculate_statistics(data2)
    
    t_stat, p_val = independent_t_test(data1, data2)
    d = cohens_d(data1, data2)
    lev_stat, lev_p = levene_test(data1, data2)
    
    return ComparisonResult(
        group1_stats=stats1,
        group2_stats=stats2,
        t_statistic=t_stat,
        p_value=p_val,
        cohens_d=d,
        levene_stat=lev_stat,
        levene_p=lev_p,
        significant=p_val < alpha
    )


def fit_convergence_curve(convergence: List[float],
                         model: str = "exponential") -> Dict[str, Any]:
    """Fit convergence curve to theoretical model"""
    y = np.array(convergence)
    x = np.arange(len(y))
    
    valid_mask = y > 0
    x_valid = x[valid_mask]
    y_valid = y[valid_mask]
    
    if len(y_valid) < 3:
        return {"model": model, "fitted": False, "params": None, "r_squared": 0.0}
        
    if model == "exponential":
        log_y = np.log(y_valid)
        slope, intercept, r_value, _, _ = stats.linregress(x_valid, log_y)
        params = {"a": np.exp(intercept), "b": slope}
        fitted = params["a"] * np.exp(params["b"] * x)
        
    elif model == "power":
        x_shifted = x_valid + 1
        log_x = np.log(x_shifted)
        log_y = np.log(y_valid)
        slope, intercept, r_value, _, _ = stats.linregress(log_x, log_y)
        params = {"a": np.exp(intercept), "b": slope}
        fitted = params["a"] * (x + 1) ** params["b"]
        
    else:
        raise ValueError(f"Unknown model: {model}")
        
    return {
        "model": model,
        "fitted": True,
        "params": params,
        "r_squared": r_value ** 2,
        "fitted_curve": fitted.tolist()
    }


def save_results_json(data: Any, filepath: str) -> str:
    """Save results to JSON file"""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, 'w') as f:
        json.dump(data, f, indent=2, default=str)
        
    return str(path)


def save_results_csv(data: List[Dict], filepath: str,
                    fieldnames: Optional[List[str]] = None) -> str:
    """Save results to CSV file"""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    if not data:
        return str(path)
        
    if fieldnames is None:
        fieldnames = list(data[0].keys())
        
    with open(path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(data)
        
    return str(path)


def load_results_json(filepath: str) -> Dict[str, Any]:
    """Load results from JSON file"""
    with open(filepath, 'r') as f:
        return json.load(f)


def aggregate_metrics(results: List[Dict[str, Any]],
                     group_by: List[str],
                     metrics: List[str]) -> List[Dict[str, Any]]:
    """Aggregate metrics by specified grouping keys"""
    from collections import defaultdict
    
    grouped = defaultdict(list)
    for r in results:
        key = tuple(r.get(k) for k in group_by)
        grouped[key].append(r)
        
    aggregated = []
    for key, group in grouped.items():
        agg_result = dict(zip(group_by, key))
        agg_result["count"] = len(group)
        
        for metric in metrics:
            values = [g.get(metric) for g in group if g.get(metric) is not None]
            if values:
                agg_result[f"{metric}_mean"] = float(np.mean(values))
                agg_result[f"{metric}_std"] = float(np.std(values))
                agg_result[f"{metric}_min"] = float(np.min(values))
                agg_result[f"{metric}_max"] = float(np.max(values))
                
        aggregated.append(agg_result)
        
    return aggregated


def format_scientific(value: float, precision: int = 2) -> str:
    """Format number in scientific notation"""
    return f"{value:.{precision}e}"


def generate_latex_table(data: List[Dict[str, Any]],
                        columns: List[str],
                        caption: str = "",
                        label: str = "") -> str:
    """Generate LaTeX table from data"""
    col_spec = "|" + "c|" * len(columns)
    
    lines = [
        "\\begin{table}[htbp]",
        "\\centering",
        f"\\begin{{tabular}}{{{col_spec}}}",
        "\\hline",
        " & ".join(columns) + " \\\\",
        "\\hline"
    ]
    
    for row in data:
        values = []
        for col in columns:
            val = row.get(col, "")
            if isinstance(val, float):
                val = format_scientific(val)
            values.append(str(val))
        lines.append(" & ".join(values) + " \\\\")
        
    lines.extend([
        "\\hline",
        "\\end{tabular}",
        f"\\caption{{{caption}}}",
        f"\\label{{{label}}}",
        "\\end{table}"
    ])
    
    return "\n".join(lines)


class ResultsCache:
    """Simple in-memory cache for computed results"""
    
    def __init__(self, max_size: int = 1000):
        self.cache: Dict[str, Any] = {}
        self.max_size = max_size
        self.access_order: List[str] = []
        
    def get(self, key: str) -> Optional[Any]:
        if key in self.cache:
            self.access_order.remove(key)
            self.access_order.append(key)
            return self.cache[key]
        return None
        
    def set(self, key: str, value: Any) -> None:
        if key in self.cache:
            self.access_order.remove(key)
        elif len(self.cache) >= self.max_size:
            oldest = self.access_order.pop(0)
            del self.cache[oldest]
            
        self.cache[key] = value
        self.access_order.append(key)
        
    def clear(self) -> None:
        self.cache.clear()
        self.access_order.clear()


def hash_coordinates(coords: np.ndarray) -> str:
    """Generate hash for coordinate array (for memoization)"""
    return hash(coords.tobytes())
