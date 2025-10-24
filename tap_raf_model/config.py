"""
Configuration parameters for TAP-RAF simulations

Default values from Hordijk et al. (2023), Section 2, page 7
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TAPParameters:
    """Parameters for the TAP model simulation"""

    # Core TAP parameters
    M0: int = 10                    # Initial number of goods (food set size)
    K: int = 4                      # Maximum number of parents per good
    alpha: float = 0.01             # Base combination probability (α^i for i parents)
    M_threshold: int = 1000         # Stop simulation when Mt >= M_threshold

    # Catalysis parameters
    p_catalysis: float = 0.0044     # Probability of catalysis assignment
    allow_food_catalysis: bool = True  # Whether food set items can be catalysts

    # Death rate (extension)
    mu: float = 0.0                 # Death rate (probability good becomes unavailable)

    # Simulation control
    max_time_steps: int = 10000     # Maximum time steps (safety limit)
    random_seed: Optional[int] = None  # For reproducibility

    def __post_init__(self):
        """Validate parameters"""
        assert self.M0 > 0, "M0 must be positive"
        assert self.K > 0, "K must be positive"
        assert 0 < self.alpha < 1, "alpha must be in (0, 1)"
        assert self.M_threshold > self.M0, "M_threshold must exceed M0"
        assert 0 <= self.p_catalysis <= 1, "p_catalysis must be in [0, 1]"
        assert 0 <= self.mu < 1, "mu must be in [0, 1)"


# Standard parameter sets for reproducing figures
FIGURE_3_PARAMS = TAPParameters(
    M0=10, K=4, alpha=0.01, M_threshold=1000,
    p_catalysis=0.0044  # Will vary from 0.0030 to 0.0060
)

FIGURE_4_PARAMS = TAPParameters(
    M0=10, K=4, alpha=0.01, M_threshold=1000,
    p_catalysis=0.0044
)

FIGURE_5_PARAMS = TAPParameters(
    M0=10, K=4, alpha=0.01, M_threshold=1000,
    p_catalysis=0.0100
)

FIGURE_6_PARAMS = TAPParameters(
    M0=10, K=4, alpha=0.01, M_threshold=1000,
    p_catalysis=0.0044,
    allow_food_catalysis=False  # Key difference for irrRAF analysis
)
