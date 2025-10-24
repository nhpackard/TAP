# TAP-RAF Model: Technological Evolution Simulation

Python implementation combining the **Theory of the Adjacent Possible (TAP)** with **Reflexively Autocatalytic and Food-generated (RAF)** sets to model technological evolution through combinatorial innovation.

This code reproduces results from:

> Hordijk, W., Kauffman, S., & Koppl, R. (2023). Emergence of autocatalytic sets in a simple model of technological evolution. *Journal of Evolutionary Economics*, 33, 1519-1535.

## Key Features

- ✅ **TAP Model**: Simulation of combinatorial innovation (Algorithm 1 from paper)
- ✅ **RAF Detection**: Efficient algorithm for finding autocatalytic sets
- ✅ **Figure Reproduction**: Reproduces Figures 3, 4, 5, and 6 from the paper
- ✅ **Multiprocessing**: Parallel execution for large-scale simulations
- ✅ **Extensions**: Death rate μ mechanism
- ✅ **Interactive**: Jupyter notebook for exploration

## Quick Start

### Installation

```bash
# Clone repository
cd /Users/n/Projects/TAP

# Install dependencies
pip install -r requirements.txt

# Install package in development mode
pip install -e .
```

### Basic Usage

```python
from tap_raf_model.config import TAPParameters
from tap_raf_model.core.tap_model import TAPModel
from tap_raf_model.core.raf_analyzer import RAFAnalyzer

# Configure parameters (from paper: M0=10, K=4, α=0.01, M=1000, pc=0.0044)
params = TAPParameters(
    M0=10,
    K=4,
    alpha=0.01,
    M_threshold=1000,
    p_catalysis=0.0044
)

# Run simulation
model = TAPModel(params)
result = model.run()

# Detect autocatalytic set
analyzer = RAFAnalyzer(result.network, result.food_set)
max_raf = analyzer.find_max_raf()

print(f"Network: {result.final_num_goods} goods, {result.network.num_transformations} transformations")
print(f"RAF: {len(max_raf)} transformations ({len(max_raf)/result.network.num_transformations:.1%} of network)")
```

### Generate Figures

```python
from tap_raf_model.analysis.figures import generate_all_figures

# Generate all figures (WARNING: full run takes hours)
generate_all_figures(
    n_runs_fig3=100,   # Reduce for testing (paper uses 1000)
    n_runs_fig4=100,   # Reduce for testing (paper uses 1000)
    output_dir="figures",
    n_processes=4      # Adjust for your CPU
)
```

### Interactive Exploration

```bash
cd tap_raf_model/notebooks
jupyter notebook exploration.ipynb
```

## Project Structure

```
TAP/
├── tap_raf_model/                        # Main package
│   ├── __init__.py                       # Package initialization
│   ├── config.py                         # Model parameters and configurations
│   ├── core/                             # Core simulation engine
│   │   ├── __init__.py                   # Core module exports
│   │   ├── good.py                       # Good (product/artifact) class
│   │   ├── transformation.py             # ProductTransformation class
│   │   ├── network.py                    # Network with NetworkX backend
│   │   ├── tap_model.py                  # TAP simulation engine (Algorithm 1)
│   │   └── raf_analyzer.py               # RAF detection algorithms
│   ├── analysis/                         # Analysis and visualization
│   │   ├── __init__.py                   # Analysis module exports
│   │   ├── figures.py                    # Generate Figures 3, 4, 5, 6
│   │   └── statistics.py                 # Statistical utilities
│   ├── notebooks/                        # Jupyter notebooks
│   │   └── exploration.ipynb             # Interactive exploration and examples
│   └── tests/                            # Unit tests
│       ├── __init__.py                   # Test module initialization
│       └── test_basic.py                 # Basic functionality tests
├── Docs/                                 # Research papers and documentation
│   ├── 2023 Hordijk Kauffman Koppl as published.pdf
│   ├── Steel_et_al_2020_TAP_birth_death.pdf
│   └── WorkshopAbstract.txt
├── requirements.txt                      # Python dependencies
├── setup.py                              # Package installation script
├── CLAUDE.md                             # Developer guide for Claude Code
└── README.md                             # This file
```

## Model Overview

### TAP Model

New goods are created by combining existing goods:

1. For each number of parents `i` (1 to K):
   - Expected new goods: `s_i = α^i × C(Mt, i)`
   - Actual new goods: `r_i ~ Poisson(s_i)`
2. Each new good assigned random catalysts with probability `pc`

This produces the characteristic "hockey stick" growth pattern.

### RAF Sets

A **RAF (Reflexively Autocatalytic and Food-generated) set** is a subset of transformations where:

1. Each transformation is **catalyzed** by at least one good in the RAF
2. Each good can be **produced** from the food set via RAF transformations

RAF sets represent **mutualistic economic networks** where goods facilitate each other's production.

### Key Result

**Evolution and mutualism are compatible**: The TAP process (evolution) almost certainly creates RAF sets (mutualism) above a critical catalysis probability.

## Figures from Paper

| Figure | Description | Command |
|--------|-------------|---------|
| **Figure 3** | Probability of RAF vs catalysis probability (S-curve) | `generate_figure_3()` |
| **Figure 4** | RAF size distributions (scatter + histogram) | `generate_figure_4()` |
| **Figure 5** | Time series and robustness analysis | `generate_figure_5()` |
| **Figure 6** | Irreducible RAF size distribution | `generate_figure_6()` |

## Model Parameters

The `TAPParameters` class in `config.py` defines all simulation parameters. Default values from paper (Section 2, page 7):

| Parameter | Default | Description |
|-----------|---------|-------------|
| **M0** | 10 | **Initial goods** - Size of the food set (basic building blocks available from the environment) |
| **K** | 4 | **Maximum parents** - Maximum number of goods that can be combined to create a new good |
| **alpha** (α) | 0.01 | **Base combination probability** - Probability α^i that a random combination of i goods produces something useful |
| **M_threshold** | 1000 | **Stopping threshold** - Simulation stops when the number of goods Mt reaches this value |
| **p_catalysis** (pc) | 0.0044 | **Catalysis probability** - Probability that a good catalyzes a given transformation (KEY PARAMETER) |
| **allow_food_catalysis** | True | **Food as catalysts** - Whether initial food set items can act as catalysts |
| **mu** (μ) | 0.0 | **Death rate** - Probability per time step that a non-food good "dies" and becomes unavailable |
| **max_time_steps** | 10000 | **Safety limit** - Maximum time steps to prevent infinite loops |
| **random_seed** | None | **Random seed** - For reproducible simulations (None = random) |

### Parameter Details

**Critical catalysis probability**: `pc ≈ 0.0044` gives `Pr[RAF] ≈ 0.5`

- **Lower pc** (< 0.003): RAFs almost never form
- **Critical pc** (≈ 0.0044): RAFs form in ~50% of runs
- **Higher pc** (> 0.006): RAFs almost always form

**Combination probability**: New goods from i parents have probability `α^i` per combination, with expected count `s_i = α^i × C(Mt, i)` and actual count `r_i ~ Poisson(s_i)`

**Death rate extension**: When `μ > 0`, non-food goods die with probability μ at each time step. Dead goods:
- Cannot be used as parents for new goods
- Can still exist in the network
- Simulates technological obsolescence or resource depletion

## Testing

```bash
# Run all tests
pytest tap_raf_model/tests/ -v

# Run specific test
pytest tap_raf_model/tests/test_basic.py::test_tap_simulation_basic -v

# With coverage
pytest tap_raf_model/tests/ --cov=tap_raf_model --cov-report=html
```

## Performance Notes

- **Caching**: Network caches producible goods for efficiency
- **NetworkX**: Fast graph operations
- **Multiprocessing**: Figure generation uses all available CPUs
- **Typical runtime**:
  - Single simulation (M=1000): ~1-10 seconds
  - Figure 3 (1000 runs × 16 values): ~1-4 hours (with multiprocessing)
  - Figure 4 (1000 runs): ~15-60 minutes (with multiprocessing)

## Extensions

### Death Rate μ

Non-food goods can "die" with probability μ per time step. Dead goods cannot be used as parents for new goods.

```python
params = TAPParameters(
    M0=10, K=4, alpha=0.01, M_threshold=1000,
    p_catalysis=0.005,
    mu=0.1  # 10% death rate
)
```

### Future Extensions (Not Yet Implemented)

- **Power-law catalysis**: Some goods catalyze many transformations
- **Partitioned markets**: Specialized sub-economies with cross-catalysis

## References

### Primary Paper
Hordijk, W., Kauffman, S., & Koppl, R. (2023). Emergence of autocatalytic sets in a simple model of technological evolution. *Journal of Evolutionary Economics*, 33, 1519-1535. [[Paper]](Docs/2023%20Hordijk%20Kauffman%20Koppl%20as%20published.pdf)

### TAP Model
Steel, M., Hordijk, W., & Kauffman, S. A. (2020). Dynamics of a birth-death process based on combinatorial innovation. *Journal of Theoretical Biology*, 491, 110187. [[Paper]](Docs/Steel_et_al_2020_TAP_birth_death.pdf)

### RAF Theory
- Hordijk, W., & Steel, M. (2004). Detecting autocatalytic, self-sustaining sets in chemical reaction systems. *Journal of Theoretical Biology*, 227(4), 451-461.
- Hordijk, W., & Steel, M. (2017). Chasing the tail: The emergence of autocatalytic networks. *BioSystems*, 152, 1-10.

## Citation

If you use this code, please cite this repo:

https://github.com/nhpackard/TAP

and the original paper:

```bibtex
@article{hordijk2023emergence,
  title={Emergence of autocatalytic sets in a simple model of technological evolution},
  author={Hordijk, Wim and Kauffman, Stuart and Koppl, Roger},
  journal={Journal of Evolutionary Economics},
  volume={33},
  pages={1519--1535},
  year={2023},
  publisher={Springer}
}
```

## License

This is research code implementing the model from the cited paper. Please check with the paper authors regarding licensing.

## Contact

For questions about the implementation, open an issue or see CLAUDE.md for development guidelines.
