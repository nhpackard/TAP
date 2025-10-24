"""
Statistical analysis utilities for TAP-RAF simulations
"""

import numpy as np
from typing import Dict, List, Tuple
from ..core.raf_analyzer import RAF


def compute_raf_statistics(rafs: List[RAF]) -> Dict:
    """
    Compute statistics over a collection of RAFs

    Args:
        rafs: List of RAF objects

    Returns:
        Dictionary with statistics
    """
    sizes = [len(raf) for raf in rafs]
    has_raf = [len(raf) > 0 for raf in rafs]

    stats = {
        'n_rafs': len(rafs),
        'n_with_raf': sum(has_raf),
        'probability': sum(has_raf) / len(rafs) if len(rafs) > 0 else 0,
        'mean_size': np.mean(sizes) if sizes else 0,
        'std_size': np.std(sizes) if sizes else 0,
        'median_size': np.median(sizes) if sizes else 0,
        'min_size': np.min(sizes) if sizes else 0,
        'max_size': np.max(sizes) if sizes else 0
    }

    return stats


def compute_irr_raf_statistics(irr_rafs: List[RAF]) -> Dict:
    """
    Compute statistics for irreducible RAFs

    Args:
        irr_rafs: List of irrRAF objects

    Returns:
        Dictionary with statistics including overlap analysis
    """
    sizes = [len(irr) for irr in irr_rafs]

    # Compute pairwise overlaps
    overlaps = []
    for i in range(len(irr_rafs)):
        for j in range(i + 1, len(irr_rafs)):
            overlap = irr_rafs[i].overlaps_with(irr_rafs[j])
            overlaps.append(overlap)

    stats = {
        'n_irrrafs': len(irr_rafs),
        'mean_size': np.mean(sizes) if sizes else 0,
        'std_size': np.std(sizes) if sizes else 0,
        'median_size': np.median(sizes) if sizes else 0,
        'min_size': np.min(sizes) if sizes else 0,
        'max_size': np.max(sizes) if sizes else 0,
        'mean_overlap': np.mean(overlaps) if overlaps else 0,
        'std_overlap': np.std(overlaps) if overlaps else 0,
        'n_comparisons': len(overlaps)
    }

    return stats


def compute_robustness_statistics(robustness: Dict[int, int]) -> Dict:
    """
    Compute statistics for RAF robustness analysis

    Args:
        robustness: Dictionary mapping transformation ID to RAF size reduction

    Returns:
        Dictionary with statistics
    """
    reductions = list(robustness.values())

    stats = {
        'n_transformations': len(reductions),
        'mean_reduction': np.mean(reductions) if reductions else 0,
        'std_reduction': np.std(reductions) if reductions else 0,
        'median_reduction': np.median(reductions) if reductions else 0,
        'min_reduction': np.min(reductions) if reductions else 0,
        'max_reduction': np.max(reductions) if reductions else 0,
        'n_critical': sum(1 for r in reductions if r > 100),  # Large impact
        'n_minor': sum(1 for r in reductions if r <= 1)  # Minimal impact
    }

    return stats
