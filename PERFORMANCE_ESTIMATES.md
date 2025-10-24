# Performance Estimates for Apple M3 Max (16 cores)

**System**: Apple M3 Max, 16 cores
**Date**: 2025-10-24

---

## Single Simulation Timing

**Parameters**: M0=10, K=4, α=0.01, M_threshold=1000, pc=0.0044

| Phase | Time | Notes |
|-------|------|-------|
| TAP simulation to Mt=1000 | 0.5-2 sec | Depends on stochastic growth rate |
| RAF detection (maxRAF) | 0.1-0.5 sec | Depends on network size (~1250 transformations) |
| **Total per run** | **0.6-2.5 sec** | Average: ~1.5 sec |

---

## Figure Generation Time Estimates

### Figure 3: Probability of RAF vs pc

**Setup**:
- 16 different pc values (0.0030 to 0.0060, increment 0.0002)
- 1000 runs per pc value
- **Total**: 16,000 simulations

**Timing**:
```
Serial (1 core):     16,000 runs × 1.5 sec = 24,000 sec = 6.7 hours
Parallel (16 cores): 16,000 runs × 1.5 sec / 16 = 1,500 sec = 25 minutes
Overhead estimate:   +10% for multiprocessing overhead
```

**Estimated time**: **28-35 minutes** with 16 cores

---

### Figure 4: RAF Size Distributions

**Setup**:
- 1000 runs
- pc = 0.0044

**Timing**:
```
Serial (1 core):     1,000 runs × 1.5 sec = 1,500 sec = 25 minutes
Parallel (16 cores): 1,000 runs × 1.5 sec / 16 = 94 sec = 1.6 minutes
Overhead estimate:   +10%
```

**Estimated time**: **2-3 minutes** with 16 cores

---

### Figure 5: Time Series and Robustness

**Setup**:
- 1 run with pc = 0.0100 (higher to see RAF emergence)
- Robustness analysis: Remove each transformation individually

**Timing**:
```
Single simulation:        ~2 sec
RAF detection over time:  ~5 sec (sampled every 10 steps)
Robustness analysis:      1100 transformations × 0.2 sec = 220 sec = 3.7 min
```

**Estimated time**: **4-5 minutes** (single-threaded)

---

### Figure 6: Irreducible RAF Sizes

**Setup**:
- 1 run with pc = 0.0044, food NOT catalysts
- Sample 100 irreducible RAFs from maxRAF

**Timing**:
```
Single simulation:        ~2 sec
Find maxRAF:              ~0.5 sec
Find 100 irrRAFs:         100 × 2 sec = 200 sec = 3.3 min
  (each irrRAF requires iterative reduction)
```

**Estimated time**: **3.5-4 minutes** (single-threaded, could parallelize)

---

## Total Time for All Figures

### Quick Test (Reduced Parameters)
```
Figure 3: 100 runs/pc × 16 values = 1,600 runs
  Parallel time: ~1.5-2 minutes

Figure 4: 100 runs
  Parallel time: ~10-15 seconds

Figure 5: 1 run + robustness
  Serial time: ~4-5 minutes

Figure 6: 1 run + 100 irrRAFs
  Serial time: ~3.5-4 minutes

TOTAL (quick test): ~10-12 minutes
```

### Full Paper Parameters
```
Figure 3: 16,000 runs
  Parallel time: ~28-35 minutes

Figure 4: 1,000 runs
  Parallel time: ~2-3 minutes

Figure 5: 1 run + robustness
  Serial time: ~4-5 minutes

Figure 6: 1 run + 100 irrRAFs
  Serial time: ~3.5-4 minutes

TOTAL (full paper): ~40-50 minutes
```

---

## Optimization Recommendations

### Already Implemented
✅ Multiprocessing for Figures 3 & 4
✅ Network caching for producible goods
✅ NetworkX for efficient graph operations
✅ Numpy/Scipy for fast numerical operations

### Potential Further Optimizations

1. **Figure 5 Robustness** (currently serial):
   - Parallelize removal tests across cores
   - **Potential speedup**: 3.7 min → ~15 sec (16× faster)

2. **Figure 6 irrRAF Finding** (currently serial):
   - Parallelize irrRAF search
   - **Potential speedup**: 3.3 min → ~12 sec (16× faster)

3. **JIT Compilation** (Numba):
   - Compile hot loops in TAP step
   - **Potential speedup**: 10-30% overall

4. **Cython/C Extension**:
   - RAF detection inner loops
   - **Potential speedup**: 20-50% for RAF finding

---

## Memory Requirements

**Per simulation**:
- Network with ~1,250 goods and ~1,250 transformations
- NetworkX graph: ~2-5 MB
- State history: ~0.5 MB

**Figure 3 (16,000 runs in parallel)**:
- Peak memory: ~100-200 MB (16 concurrent runs × ~10 MB each)
- Safe with 16+ GB RAM ✅

**Worst case (all figures)**:
- Peak memory: ~200-300 MB
- Very comfortable on your system ✅

---

## Practical Runtime Examples

### Scenario 1: Quick Validation (100 runs)
```bash
python3 -c "
from tap_raf_model.analysis.figures import generate_all_figures
generate_all_figures(n_runs_fig3=100, n_runs_fig4=100, n_processes=16)
"
```
**Time**: ~10-12 minutes

### Scenario 2: Full Paper Reproduction (1000 runs)
```bash
python3 -c "
from tap_raf_model.analysis.figures import generate_all_figures
generate_all_figures(n_runs_fig3=1000, n_runs_fig4=1000, n_processes=16)
"
```
**Time**: ~40-50 minutes

### Scenario 3: High-Quality Results (10,000 runs for smooth curves)
```bash
python3 -c "
from tap_raf_model.analysis.figures import generate_all_figures
generate_all_figures(n_runs_fig3=10000, n_runs_fig4=10000, n_processes=16)
"
```
**Time**: ~5-6 hours

---

## Recommended Workflow

1. **Initial Test** (5 runs): Verify code works
   - Time: <1 minute
   - Command: `generate_figure_3(n_runs=5, n_processes=4)`

2. **Quick Validation** (100 runs): Check qualitative behavior
   - Time: ~10-12 minutes
   - Get rough S-curve, size distributions

3. **Paper Reproduction** (1000 runs): Match paper exactly
   - Time: ~40-50 minutes
   - Publishable quality

4. **High Quality** (10,000 runs): Smooth curves for presentations
   - Time: ~5-6 hours
   - Run overnight or during lunch

---

## Performance Monitoring

During execution, you can monitor progress:

```bash
# Watch CPU usage
top -pid $(pgrep -f python)

# Monitor progress (figures.py prints updates)
# You'll see: "Testing pc = 0.0030... Pr[RAF] = 0.123"
```

---

## Bottleneck Analysis

**Current bottlenecks** (ranked by impact):

1. **Figure 3 volume** (16,000 runs)
   - ✅ Already parallelized
   - Current: ~30 min
   - Best possible: ~25 min (overhead limit)

2. **Figure 5 robustness** (1,100 sequential RAF detections)
   - ⚠️ Not parallelized
   - Current: ~3.7 min
   - Parallelizable to: ~15 sec

3. **Figure 6 irrRAF search** (100 sequential reductions)
   - ⚠️ Not parallelized
   - Current: ~3.3 min
   - Parallelizable to: ~12 sec

4. **Individual RAF detection** (~0.5 sec each)
   - ✅ Already well-optimized with caching
   - Hard to improve further without C/Cython

---

## Comparison: Your System vs. Typical Laptop

| System | Cores | Fig 3 (1000 runs) | Total (all figs) |
|--------|-------|-------------------|------------------|
| **Your M3 Max** | **16** | **~30 min** | **~45 min** |
| M1 MacBook Air | 8 | ~50 min | ~1.2 hours |
| Intel i5 Laptop | 4 | ~1.5 hours | ~2 hours |
| Intel i7 Desktop | 8 | ~50 min | ~1.2 hours |

**Your system is ~2-4× faster than typical laptops** 🚀

---

## Conclusion

With your **Apple M3 Max (16 cores)**:

- ✅ **Full paper reproduction**: ~40-50 minutes
- ✅ **Quick validation**: ~10-12 minutes
- ✅ **Memory**: No issues (plenty of headroom)
- ✅ **Optimal core usage**: 16 cores fully utilized

**Recommendation**: Run full paper parameters (1000 runs). It's fast enough on your system that you don't need to compromise on quality.
