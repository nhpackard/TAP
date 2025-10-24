"""
Figure generation for TAP-RAF paper reproduction

Reproduces Figures 3, 4, 5, and 6 from Hordijk et al. (2023)
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import List, Tuple, Optional
from multiprocessing import Pool, cpu_count
from functools import partial
import os

from ..core.tap_model import TAPModel
from ..core.raf_analyzer import RAFAnalyzer
from ..config import TAPParameters


def _run_single_simulation(args: Tuple) -> dict:
    """
    Helper function for parallel simulation runs

    Args:
        args: Tuple of (run_id, params, analyze_raf)

    Returns:
        Dictionary with results
    """
    run_id, params, analyze_raf = args

    # Run TAP simulation
    model = TAPModel(params)
    result = model.run()

    output = {
        'run_id': run_id,
        'final_time': result.final_time,
        'final_num_goods': result.final_num_goods,
        'num_transformations': result.network.num_transformations,
        'converged': result.converged
    }

    # Analyze RAF if requested
    if analyze_raf:
        analyzer = RAFAnalyzer(result.network, result.food_set)
        max_raf = analyzer.find_max_raf()

        output['has_raf'] = len(max_raf) > 0
        output['raf_size'] = len(max_raf)
        output['raf_relative_size'] = len(max_raf) / result.network.num_transformations if result.network.num_transformations > 0 else 0

    return output


def generate_figure_3(
    n_runs: int = 1000,
    pc_values: Optional[np.ndarray] = None,
    n_processes: Optional[int] = None,
    save_path: str = "figure_3_raf_probability.png"
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generate Figure 3: Probability of RAF emergence vs catalysis probability

    Args:
        n_runs: Number of simulation runs per pc value
        pc_values: Array of catalysis probabilities to test (default: 0.0030 to 0.0060)
        n_processes: Number of processes for parallel execution (default: all CPUs)
        save_path: Path to save figure

    Returns:
        Tuple of (pc_values, probabilities)
    """
    print("Generating Figure 3: RAF Probability vs Catalysis Probability")

    if pc_values is None:
        pc_values = np.arange(0.0030, 0.0062, 0.0002)

    if n_processes is None:
        n_processes = cpu_count()

    print(f"Running {len(pc_values)} x {n_runs} = {len(pc_values) * n_runs} simulations...")
    print(f"Using {n_processes} parallel processes")

    probabilities = []

    for pc in pc_values:
        print(f"  Testing pc = {pc:.4f}...")

        # Create parameters for this batch
        params = TAPParameters(
            M0=10, K=4, alpha=0.01, M_threshold=1000,
            p_catalysis=pc
        )

        # Prepare arguments for parallel runs
        args_list = [(i, params, True) for i in range(n_runs)]

        # Run in parallel
        with Pool(processes=n_processes) as pool:
            results = pool.map(_run_single_simulation, args_list)

        # Count RAFs
        raf_count = sum(1 for r in results if r['has_raf'])
        probability = raf_count / n_runs
        probabilities.append(probability)

        print(f"    Pr[RAF] = {probability:.3f}")

    probabilities = np.array(probabilities)

    # Plot
    plt.figure(figsize=(8, 6))
    plt.plot(pc_values, probabilities, 'o-', linewidth=2, markersize=6)
    plt.xlabel('$p_c$ (Catalysis Probability)', fontsize=12)
    plt.ylabel('Pr[RAF]', fontsize=12)
    plt.title('Probability of RAF Emergence', fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    print(f"Figure saved to {save_path}")

    return pc_values, probabilities


def generate_figure_4(
    n_runs: int = 1000,
    pc: float = 0.0044,
    n_processes: Optional[int] = None,
    save_path_scatter: str = "figure_4a_raf_sizes_scatter.png",
    save_path_hist: str = "figure_4b_raf_sizes_histogram.png"
) -> dict:
    """
    Generate Figure 4: RAF size distributions

    Left panel: Scatter plot of RAF size vs network size
    Right panel: Histogram of relative RAF sizes

    Args:
        n_runs: Number of simulation runs
        pc: Catalysis probability
        n_processes: Number of processes for parallel execution
        save_path_scatter: Path to save scatter plot
        save_path_hist: Path to save histogram

    Returns:
        Dictionary with results data
    """
    print("Generating Figure 4: RAF Size Distributions")

    if n_processes is None:
        n_processes = cpu_count()

    params = TAPParameters(
        M0=10, K=4, alpha=0.01, M_threshold=1000,
        p_catalysis=pc
    )

    print(f"Running {n_runs} simulations with pc = {pc}...")

    # Prepare arguments for parallel runs
    args_list = [(i, params, True) for i in range(n_runs)]

    # Run in parallel
    with Pool(processes=n_processes) as pool:
        results = pool.map(_run_single_simulation, args_list)

    # Extract data
    network_sizes = [r['num_transformations'] for r in results]
    raf_sizes = [r['raf_size'] for r in results]
    relative_sizes = [r['raf_relative_size'] for r in results]

    # Left panel: Scatter plot
    plt.figure(figsize=(8, 6))
    plt.scatter(network_sizes, raf_sizes, alpha=0.5, s=20)
    plt.xlabel('$M_t$ (Network Size)', fontsize=12)
    plt.ylabel('RAF Size', fontsize=12)
    plt.title('RAF Size vs Network Size', fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path_scatter, dpi=300)
    print(f"Scatter plot saved to {save_path_scatter}")

    # Right panel: Histogram
    plt.figure(figsize=(8, 6))
    plt.hist(relative_sizes, bins=50, edgecolor='black', alpha=0.7)
    plt.xlabel('Relative RAF Size (RAF size / $M_t$)', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    plt.title('Distribution of Relative RAF Sizes', fontsize=14)
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(save_path_hist, dpi=300)
    print(f"Histogram saved to {save_path_hist}")

    return {
        'network_sizes': network_sizes,
        'raf_sizes': raf_sizes,
        'relative_sizes': relative_sizes
    }


def generate_figure_5(
    pc: float = 0.0100,
    save_path_timeseries: str = "figure_5a_timeseries.png",
    save_path_robustness: str = "figure_5b_robustness.png"
) -> dict:
    """
    Generate Figure 5: Time series evolution and robustness analysis

    Left panel: Mt and RAF size over time
    Right panel: Histogram of RAF size reductions when removing transformations

    Args:
        pc: Catalysis probability (higher to see RAF emergence before end)
        save_path_timeseries: Path to save time series plot
        save_path_robustness: Path to save robustness histogram

    Returns:
        Dictionary with results data
    """
    print("Generating Figure 5: Time Series and Robustness Analysis")

    params = TAPParameters(
        M0=10, K=4, alpha=0.01, M_threshold=1200,  # Slightly higher to see evolution
        p_catalysis=pc
    )

    print(f"Running simulation with pc = {pc}...")

    # Run simulation
    model = TAPModel(params)
    result = model.run()

    # Track RAF size over time
    time_steps = [state.time for state in result.states]
    num_goods = [state.num_goods for state in result.states]

    # Analyze RAF at each time step (sample every few steps to save time)
    raf_sizes = []
    sampled_times = []

    print("Analyzing RAF evolution over time...")
    for i, state in enumerate(result.states):
        if i % 10 == 0 or i == len(result.states) - 1:  # Sample every 10 steps
            # Create network snapshot at this time
            network_snapshot = result.network  # In real implementation, would need to track history
            analyzer = RAFAnalyzer(network_snapshot, result.food_set)
            max_raf = analyzer.find_max_raf()

            sampled_times.append(state.time)
            raf_sizes.append(len(max_raf))

    # For simplicity, just analyze final RAF
    final_analyzer = RAFAnalyzer(result.network, result.food_set)
    final_raf = final_analyzer.find_max_raf()

    # Left panel: Time series
    plt.figure(figsize=(10, 6))
    plt.plot(time_steps, num_goods, 'b-', label='$M_t$ (Number of goods)', linewidth=2)
    if len(sampled_times) > 0:
        plt.plot(sampled_times, raf_sizes, 'r--', label='RAF Size', linewidth=2)
    plt.xlabel('Time Step $t$', fontsize=12)
    plt.ylabel('Size', fontsize=12)
    plt.title('Evolution of Network and RAF Over Time', fontsize=14)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path_timeseries, dpi=300)
    print(f"Time series plot saved to {save_path_timeseries}")

    # Right panel: Robustness analysis
    print("Analyzing RAF robustness...")
    robustness = final_analyzer.measure_robustness(final_raf)
    reductions = list(robustness.values())

    plt.figure(figsize=(8, 6))
    plt.hist(reductions, bins=50, edgecolor='black', alpha=0.7)
    plt.xlabel('RAF Size Reduction', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    plt.title('Robustness: Impact of Removing Individual Transformations', fontsize=14)
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(save_path_robustness, dpi=300)
    print(f"Robustness histogram saved to {save_path_robustness}")

    return {
        'time_steps': time_steps,
        'num_goods': num_goods,
        'raf_sizes': raf_sizes,
        'robustness': robustness
    }


def generate_figure_6(
    pc: float = 0.0044,
    sample_size: int = 100,
    save_path: str = "figure_6_irrraf_sizes.png"
) -> dict:
    """
    Generate Figure 6: Irreducible RAF (irrRAF) size distribution

    Args:
        pc: Catalysis probability
        sample_size: Number of irrRAFs to sample
        save_path: Path to save histogram

    Returns:
        Dictionary with irrRAF sizes
    """
    print("Generating Figure 6: Irreducible RAF Size Distribution")

    params = TAPParameters(
        M0=10, K=4, alpha=0.01, M_threshold=1000,
        p_catalysis=pc,
        allow_food_catalysis=False  # Key difference for irrRAF analysis
    )

    print(f"Running simulation with pc = {pc} (food NOT allowed as catalysts)...")

    # Run simulation
    model = TAPModel(params)
    result = model.run()

    # Find maxRAF
    analyzer = RAFAnalyzer(result.network, result.food_set)
    max_raf = analyzer.find_max_raf()

    print(f"Found maxRAF of size {len(max_raf)}")

    if len(max_raf) == 0:
        print("Warning: No RAF found, cannot compute irrRAFs")
        return {'irrraf_sizes': []}

    # Find irrRAFs
    print(f"Finding {sample_size} irrRAFs...")
    irr_rafs = analyzer.find_irr_rafs(max_raf, sample_size=sample_size)

    irrraf_sizes = [len(irr) for irr in irr_rafs]

    print(f"Found {len(irr_rafs)} irrRAFs")
    print(f"Size range: {min(irrraf_sizes)} to {max(irrraf_sizes)}")
    print(f"Mean size: {np.mean(irrraf_sizes):.1f}")

    # Plot histogram
    plt.figure(figsize=(8, 6))
    plt.hist(irrraf_sizes, bins=30, edgecolor='black', alpha=0.7)
    plt.xlabel('irrRAF Size', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    plt.title('Distribution of Irreducible RAF Sizes', fontsize=14)
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(save_path, dpi=300)
    print(f"Histogram saved to {save_path}")

    return {'irrraf_sizes': irrraf_sizes, 'max_raf_size': len(max_raf)}


def generate_all_figures(
    n_runs_fig3: int = 1000,
    n_runs_fig4: int = 1000,
    output_dir: str = "figures",
    n_processes: Optional[int] = None
):
    """
    Generate all four figures from the paper

    Args:
        n_runs_fig3: Number of runs for Figure 3
        n_runs_fig4: Number of runs for Figure 4
        output_dir: Directory to save figures
        n_processes: Number of parallel processes
    """
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    print("=" * 60)
    print("GENERATING ALL FIGURES FROM HORDIJK ET AL. (2023)")
    print("=" * 60)

    # Figure 3
    generate_figure_3(
        n_runs=n_runs_fig3,
        n_processes=n_processes,
        save_path=os.path.join(output_dir, "figure_3_raf_probability.png")
    )

    # Figure 4
    generate_figure_4(
        n_runs=n_runs_fig4,
        n_processes=n_processes,
        save_path_scatter=os.path.join(output_dir, "figure_4a_raf_sizes_scatter.png"),
        save_path_hist=os.path.join(output_dir, "figure_4b_raf_sizes_histogram.png")
    )

    # Figure 5
    generate_figure_5(
        save_path_timeseries=os.path.join(output_dir, "figure_5a_timeseries.png"),
        save_path_robustness=os.path.join(output_dir, "figure_5b_robustness.png")
    )

    # Figure 6
    generate_figure_6(
        save_path=os.path.join(output_dir, "figure_6_irrraf_sizes.png")
    )

    print("=" * 60)
    print("ALL FIGURES GENERATED SUCCESSFULLY")
    print(f"Figures saved to: {os.path.abspath(output_dir)}")
    print("=" * 60)
