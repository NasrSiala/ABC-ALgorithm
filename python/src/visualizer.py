"""
Visualization Module for ABC Algorithm Results
Generates publication-ready figures
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import json
import logging

matplotlib.use('Agg')

logger = logging.getLogger(__name__)


class ABCVisualizer:
    """Generates visualizations for ABC algorithm results"""
    
    def __init__(self, output_dir: str = "./plots", 
                 style: str = "seaborn-v0_8-whitegrid",
                 figsize: Tuple[int, int] = (10, 6),
                 dpi: int = 150):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.figsize = figsize
        self.dpi = dpi
        
        try:
            plt.style.use(style)
        except OSError:
            plt.style.use('default')
            
        self.colors = plt.cm.tab10.colors
        
    def plot_convergence(self, 
                         convergence_data: Dict[str, List[float]],
                         title: str = "Convergence Comparison",
                         log_scale: bool = True,
                         save_name: str = "convergence",
                         formats: List[str] = ["png", "pdf"]) -> List[str]:
        """Plot convergence curves for multiple runs/variants"""
        fig, ax = plt.subplots(figsize=self.figsize)
        
        for i, (label, data) in enumerate(convergence_data.items()):
            iterations = np.arange(len(data))
            color = self.colors[i % len(self.colors)]
            ax.plot(iterations, data, label=label, color=color, linewidth=2)
            
        ax.set_xlabel("Iteration", fontsize=12)
        ax.set_ylabel("Best Fitness", fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        if log_scale:
            ax.set_yscale('log')
            
        ax.legend(loc='upper right', framealpha=0.9)
        ax.grid(True, alpha=0.3)
        
        saved_paths = []
        for fmt in formats:
            path = self.output_dir / f"{save_name}.{fmt}"
            fig.savefig(path, dpi=self.dpi, bbox_inches='tight')
            saved_paths.append(str(path))
            
        plt.close(fig)
        logger.info(f"Saved convergence plot to {saved_paths}")
        return saved_paths
    
    def plot_convergence_with_std(self,
                                  mean_data: Dict[str, List[float]],
                                  std_data: Dict[str, List[float]],
                                  title: str = "Convergence with Confidence Bands",
                                  log_scale: bool = True,
                                  save_name: str = "convergence_std",
                                  formats: List[str] = ["png", "pdf"]) -> List[str]:
        """Plot convergence with standard deviation bands"""
        fig, ax = plt.subplots(figsize=self.figsize)
        
        for i, label in enumerate(mean_data.keys()):
            mean = np.array(mean_data[label])
            std = np.array(std_data.get(label, np.zeros_like(mean)))
            iterations = np.arange(len(mean))
            color = self.colors[i % len(self.colors)]
            
            ax.plot(iterations, mean, label=label, color=color, linewidth=2)
            ax.fill_between(iterations, 
                           np.maximum(mean - std, 1e-20),
                           mean + std,
                           color=color, alpha=0.2)
            
        ax.set_xlabel("Iteration", fontsize=12)
        ax.set_ylabel("Best Fitness", fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        if log_scale:
            ax.set_yscale('log')
            
        ax.legend(loc='upper right', framealpha=0.9)
        ax.grid(True, alpha=0.3)
        
        saved_paths = []
        for fmt in formats:
            path = self.output_dir / f"{save_name}.{fmt}"
            fig.savefig(path, dpi=self.dpi, bbox_inches='tight')
            saved_paths.append(str(path))
            
        plt.close(fig)
        return saved_paths
    
    def plot_box_comparison(self,
                           data: Dict[str, List[float]],
                           title: str = "Fitness Distribution Comparison",
                           ylabel: str = "Best Fitness",
                           log_scale: bool = True,
                           save_name: str = "box_comparison",
                           formats: List[str] = ["png", "pdf"]) -> List[str]:
        """Create box plots comparing different configurations"""
        fig, ax = plt.subplots(figsize=self.figsize)
        
        labels = list(data.keys())
        values = [data[l] for l in labels]
        
        bp = ax.boxplot(values, labels=labels, patch_artist=True)
        
        for i, patch in enumerate(bp['boxes']):
            patch.set_facecolor(self.colors[i % len(self.colors)])
            patch.set_alpha(0.7)
            
        ax.set_ylabel(ylabel, fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        if log_scale:
            ax.set_yscale('log')
            
        plt.xticks(rotation=45, ha='right')
        ax.grid(True, alpha=0.3, axis='y')
        
        saved_paths = []
        for fmt in formats:
            path = self.output_dir / f"{save_name}.{fmt}"
            fig.savefig(path, dpi=self.dpi, bbox_inches='tight')
            saved_paths.append(str(path))
            
        plt.close(fig)
        return saved_paths
    
    def plot_dimension_scaling(self,
                              data: Dict[str, Dict[int, float]],
                              title: str = "Performance vs Dimension",
                              ylabel: str = "Mean Best Fitness",
                              log_scale: bool = True,
                              save_name: str = "dimension_scaling",
                              formats: List[str] = ["png", "pdf"]) -> List[str]:
        """Plot performance scaling with dimension"""
        fig, ax = plt.subplots(figsize=self.figsize)
        
        for i, (label, dim_data) in enumerate(data.items()):
            dims = sorted(dim_data.keys())
            values = [dim_data[d] for d in dims]
            color = self.colors[i % len(self.colors)]
            
            ax.plot(dims, values, 'o-', label=label, color=color, 
                   linewidth=2, markersize=8)
            
        ax.set_xlabel("Dimension", fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        if log_scale:
            ax.set_yscale('log')
            
        ax.legend(loc='upper left', framealpha=0.9)
        ax.grid(True, alpha=0.3)
        
        saved_paths = []
        for fmt in formats:
            path = self.output_dir / f"{save_name}.{fmt}"
            fig.savefig(path, dpi=self.dpi, bbox_inches='tight')
            saved_paths.append(str(path))
            
        plt.close(fig)
        return saved_paths
    
    def plot_statistical_comparison(self,
                                   python_data: List[float],
                                   cpp_data: List[float],
                                   title: str = "Python vs C++ Comparison",
                                   p_value: Optional[float] = None,
                                   save_name: str = "statistical_comparison",
                                   formats: List[str] = ["png", "pdf"]) -> List[str]:
        """Create comparison bar chart with statistical annotations"""
        fig, ax = plt.subplots(figsize=(8, 6))
        
        means = [np.mean(python_data), np.mean(cpp_data)]
        stds = [np.std(python_data), np.std(cpp_data)]
        
        x = np.arange(2)
        bars = ax.bar(x, means, yerr=stds, capsize=5,
                     color=[self.colors[0], self.colors[1]], alpha=0.8)
        
        ax.set_xticks(x)
        ax.set_xticklabels(['Python', 'C++'], fontsize=12)
        ax.set_ylabel("Best Fitness", fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        if p_value is not None:
            significance = ""
            if p_value < 0.001:
                significance = "***"
            elif p_value < 0.01:
                significance = "**"
            elif p_value < 0.05:
                significance = "*"
                
            if significance:
                y_max = max(means) + max(stds)
                ax.annotate(significance, xy=(0.5, y_max * 1.05),
                           fontsize=20, ha='center')
                ax.plot([0, 1], [y_max * 1.02, y_max * 1.02], 'k-', linewidth=1)
                
        ax.grid(True, alpha=0.3, axis='y')
        
        saved_paths = []
        for fmt in formats:
            path = self.output_dir / f"{save_name}.{fmt}"
            fig.savefig(path, dpi=self.dpi, bbox_inches='tight')
            saved_paths.append(str(path))
            
        plt.close(fig)
        return saved_paths
    
    def plot_heatmap(self,
                    data: np.ndarray,
                    row_labels: List[str],
                    col_labels: List[str],
                    title: str = "Performance Heatmap",
                    xlabel: str = "Dimension",
                    ylabel: str = "Function",
                    save_name: str = "heatmap",
                    formats: List[str] = ["png", "pdf"]) -> List[str]:
        """Create heatmap visualization"""
        fig, ax = plt.subplots(figsize=self.figsize)
        
        im = ax.imshow(data, cmap='YlOrRd', aspect='auto')
        
        ax.set_xticks(np.arange(len(col_labels)))
        ax.set_yticks(np.arange(len(row_labels)))
        ax.set_xticklabels(col_labels)
        ax.set_yticklabels(row_labels)
        
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
        
        for i in range(len(row_labels)):
            for j in range(len(col_labels)):
                text = ax.text(j, i, f"{data[i, j]:.2e}",
                              ha="center", va="center", color="black", fontsize=8)
                
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.ax.set_ylabel("Value", rotation=-90, va="bottom")
        
        saved_paths = []
        for fmt in formats:
            path = self.output_dir / f"{save_name}.{fmt}"
            fig.savefig(path, dpi=self.dpi, bbox_inches='tight')
            saved_paths.append(str(path))
            
        plt.close(fig)
        return saved_paths
    
    def plot_3d_landscape(self,
                         func_name: str,
                         bounds: Tuple[float, float],
                         resolution: int = 50,
                         population: Optional[np.ndarray] = None,
                         save_name: str = "landscape_3d",
                         formats: List[str] = ["png"]) -> List[str]:
        """Create 3D visualization of objective function landscape"""
        from .benchmark_functions import get_benchmark_function
        
        func = get_benchmark_function(func_name, dimension=2)
        
        x = np.linspace(bounds[0], bounds[1], resolution)
        y = np.linspace(bounds[0], bounds[1], resolution)
        X, Y = np.meshgrid(x, y)
        
        Z = np.zeros_like(X)
        for i in range(resolution):
            for j in range(resolution):
                Z[i, j] = func(np.array([X[i, j], Y[i, j]]))
                
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_subplot(111, projection='3d')
        
        surf = ax.plot_surface(X, Y, Z, cmap='viridis', alpha=0.8,
                               linewidth=0, antialiased=True)
        
        if population is not None and population.shape[1] >= 2:
            z_pop = np.array([func(p[:2]) for p in population])
            ax.scatter(population[:, 0], population[:, 1], z_pop,
                      c='red', s=50, marker='o', label='Population')
            
        ax.set_xlabel('X1')
        ax.set_ylabel('X2')
        ax.set_zlabel('f(X)')
        ax.set_title(f'{func_name} Function Landscape', fontsize=14, fontweight='bold')
        
        fig.colorbar(surf, shrink=0.5, aspect=5)
        
        saved_paths = []
        for fmt in formats:
            path = self.output_dir / f"{save_name}.{fmt}"
            fig.savefig(path, dpi=self.dpi, bbox_inches='tight')
            saved_paths.append(str(path))
            
        plt.close(fig)
        return saved_paths
    
    def generate_all_plots(self, results_path: str) -> Dict[str, List[str]]:
        """Generate all plots from results file"""
        with open(results_path, 'r') as f:
            data = json.load(f)
            
        all_paths = {}
        
        aggregated = data.get('aggregated', [])
        
        for agg in aggregated:
            key = f"{agg['function_name']}_d{agg['dimension']}"
            
            if 'convergence_mean' in agg:
                paths = self.plot_convergence_with_std(
                    {f"{agg['variant']}": agg['convergence_mean']},
                    {f"{agg['variant']}": agg['convergence_std']},
                    title=f"Convergence: {agg['function_name']} (D={agg['dimension']})",
                    save_name=f"convergence_{key}_{agg['variant']}"
                )
                all_paths[f"convergence_{key}"] = paths
                
        functions = set(agg['function_name'] for agg in aggregated)
        for func in functions:
            func_results = [r for r in data.get('results', []) if r['function_name'] == func]
            
            if func_results:
                box_data = {}
                for r in func_results:
                    label = f"D={r['dimension']}"
                    if label not in box_data:
                        box_data[label] = []
                    box_data[label].append(r['best_fitness'])
                    
                paths = self.plot_box_comparison(
                    box_data,
                    title=f"Fitness Distribution: {func}",
                    save_name=f"box_{func}"
                )
                all_paths[f"box_{func}"] = paths
                
        logger.info(f"Generated {len(all_paths)} plot sets")
        return all_paths


def create_publication_figure(results: Dict[str, Any],
                             output_path: str,
                             format: str = "pdf") -> str:
    """Create a publication-ready multi-panel figure"""
    fig = plt.figure(figsize=(14, 10))
    
    plt.tight_layout()
    
    fig.savefig(output_path, format=format, dpi=300, bbox_inches='tight')
    plt.close(fig)
    
    return output_path
