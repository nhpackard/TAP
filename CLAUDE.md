# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**TAP-RAF Model** - Python simulation combining the Theory of the Adjacent Possible (TAP) with Reflexively Autocatalytic and Food-generated (RAF) sets to model technological evolution through combinatorial innovation.

This implementation reproduces results from:
> Hordijk, W., Kauffman, S., & Koppl, R. (2023). Emergence of autocatalytic sets in a simple model of technological evolution. *Journal of Evolutionary Economics*, 33, 1519-1535.

Key concepts:
- **TAP Model**: New goods created by combining existing goods (combinatorial innovation)
- **RAF Sets**: Autocatalytic networks where goods mutually catalyze their production
- **Reconciliation**: Shows evolution and mutualism emerge from the same process

## Repository Structure

```
TAP/
├── Docs/                                  # Research papers
│   ├── 2023 Hordijk Kauffman Koppl as published.pdf
│   ├── Steel_et_al_2020_TAP_birth_death.pdf
│   └── WorkshopAbstract.txt
├── tap_raf_model/                        # Main package
│   ├── core/                             # Core simulation engine
│   │   ├── good.py                       # Good/product class
│   │   ├── transformation.py             # Product transformation class
│   │   ├── network.py                    # Network with NetworkX backend
│   │   ├── tap_model.py                  # TAP simulation engine
│   │   └── raf_analyzer.py               # RAF detection algorithms
│   ├── analysis/                         # Analysis and visualization
│   │   ├── figures.py                    # Generate Figs 3, 4, 5, 6
│   │   └── statistics.py                 # Statistical utilities
│   ├── notebooks/                        # Jupyter notebooks
│   │   └── exploration.ipynb             # Interactive exploration
│   ├── tests/                            # Unit tests
│   │   └── test_basic.py                 # Basic functionality tests
│   └── config.py                         # Model parameters
├── requirements.txt
├── setup.py
└── CLAUDE.md                             # This file
```

## Key Commands

### Installation
```bash
# Install package in development mode
pip install -e .

# Or install dependencies only
pip install -r requirements.txt
```

### Running Tests
```bash
# Run all tests
pytest tap_raf_model/tests/ -v

# Run specific test
pytest tap_raf_model/tests/test_basic.py::test_tap_simulation_basic -v

# With coverage
pytest tap_raf_model/tests/ --cov=tap_raf_model --cov-report=html
```

### Generating Figures

From Python:
```python
from tap_raf_model.analysis.figures import generate_all_figures

# Generate all figures (WARNING: takes hours with default parameters)
generate_all_figures(
    n_runs_fig3=1000,  # Reduce for testing
    n_runs_fig4=1000,  # Reduce for testing
    output_dir="figures",
    n_processes=None   # Use all CPUs
)
```

### Running Simulations

Basic usage:
```python
from tap_raf_model.config import TAPParameters
from tap_raf_model.core.tap_model import TAPModel
from tap_raf_model.core.raf_analyzer import RAFAnalyzer

# Configure parameters
params = TAPParameters(
    M0=10,           # Initial goods (food set)
    K=4,             # Max parents per good
    alpha=0.01,      # Combination probability
    M_threshold=1000, # Stop when Mt >= 1000
    p_catalysis=0.0044 # Catalysis probability
)

# Run simulation
model = TAPModel(params)
result = model.run()

# Detect RAF
analyzer = RAFAnalyzer(result.network, result.food_set)
max_raf = analyzer.find_max_raf()

print(f"Network size: {result.final_num_goods}")
print(f"RAF size: {len(max_raf)}")
```

### Jupyter Notebook
```bash
cd tap_raf_model/notebooks
jupyter notebook exploration.ipynb
```

## Code Architecture

### Core Classes

1. **`Good`** (`core/good.py`): Represents a product/artifact
   - Tracks parents, creation time, alive/dead status
   - Supports death rate μ mechanism

2. **`ProductTransformation`** (`core/transformation.py`): Represents input → output process
   - Multiple inputs, single output
   - Set of catalysts (goods that facilitate transformation)

3. **`Network`** (`core/network.py`): Product transformation network
   - Uses NetworkX for graph operations
   - Caches producible goods calculations for performance
   - Bipartite graph: goods and transformations

4. **`TAPModel`** (`core/tap_model.py`): Main simulation engine
   - Implements Algorithm 1 from paper (page 4)
   - Poisson sampling for new goods: r_i ~ Poisson(α^i * C(Mt, i))
   - Random catalysis assignment with probability p_c
   - Optional death rate μ

5. **`RAFAnalyzer`** (`core/raf_analyzer.py`): RAF detection
   - `find_max_raf()`: Iterative removal algorithm
   - `find_irr_rafs()`: Sample irreducible RAFs
   - `measure_robustness()`: Impact of removing transformations

### Key Algorithms

**TAP Step** (Algorithm 1, page 4):
```
For i = 1 to K:
    s_i = α^i * C(Mt, i)          # Expected new goods
    r_i ~ Poisson(s_i)            # Draw from Poisson
    For j = 1 to r_i:
        Create new good from i random parents
        Assign catalysis with probability p_c
```

**RAF Detection** (Hordijk & Steel 2004):
```
Start with all transformations
Repeat until no change:
    Remove transformations that are:
        - Not catalyzed by producible goods, OR
        - Have inputs that cannot be produced
Return remaining transformations
```

### Model Parameters (config.py)

From paper (Section 2, page 7):
- **M0** = 10 (initial goods)
- **K** = 4 (max parents)
- **α** = 0.01 (base probability)
- **M** = 1000 (threshold)
- **p_c** varies:
  - Fig 3: 0.0030 to 0.0060 (16 values)
  - Fig 4: 0.0044
  - Fig 5: 0.0100
  - Fig 6: 0.0044 (food NOT catalysts)

### Performance Optimizations

1. **Caching**: Network caches producible goods computation
2. **NetworkX**: Efficient graph operations
3. **Multiprocessing**: Parallel simulation runs for figure generation
4. **Poisson sampling**: Efficient random variate generation

### Extensions Beyond Paper

1. **Death rate μ**: Goods can die with probability μ
   - Non-food goods only
   - Dead goods cannot be parents for new goods
   - Mentioned in Steel et al. (2020)

2. **Power-law catalysis** (not yet implemented)
3. **Partitioned markets** (not yet implemented)

## Development Guidelines

### Adding New Features

1. Core model changes: Edit classes in `core/`
2. New analysis: Add to `analysis/`
3. Always add tests in `tests/`
4. Update this file if architecture changes

### Testing Strategy

- Unit tests for core classes
- Integration tests for full simulations
- Validation against paper results (Figs 3-6)
- RAF detection correctness tests

### Common Issues

1. **Slow figure generation**: Reduce `n_runs` for testing
2. **No RAF found**: Increase `p_catalysis` or check `allow_food_catalysis`
3. **Memory issues with large networks**: Set `M_threshold` lower
4. **Import errors**: Ensure package installed with `pip install -e .`

## References

- **Primary**: `Docs/2023 Hordijk Kauffman Koppl as published.pdf`
- **TAP model**: `Docs/Steel_et_al_2020_TAP_birth_death.pdf`
- **RAF theory**: Hordijk & Steel (2004, 2017) - see paper references

## Development Status

✅ Core TAP simulation engine
✅ RAF detection algorithm
✅ Figure generation (Figs 3, 4, 5, 6)
✅ Death rate μ extension
✅ Multiprocessing support
✅ Basic test suite
✅ Jupyter notebook
⏳ Power-law catalysis (lower priority)
⏳ Partitioned markets (lower priority)
