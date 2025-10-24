"""Analysis tools for TAP-RAF simulations"""

from .figures import (
    generate_figure_3,
    generate_figure_4,
    generate_figure_5,
    generate_figure_6,
    generate_all_figures
)
from .statistics import (
    compute_raf_statistics,
    compute_irr_raf_statistics
)

__all__ = [
    "generate_figure_3",
    "generate_figure_4",
    "generate_figure_5",
    "generate_figure_6",
    "generate_all_figures",
    "compute_raf_statistics",
    "compute_irr_raf_statistics",
]
