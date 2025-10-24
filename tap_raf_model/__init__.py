"""
TAP-RAF Model: Simulation of technological evolution combining TAP and RAF models

This package implements the model from:
Hordijk, W., Kauffman, S., & Koppl, R. (2023). Emergence of autocatalytic sets
in a simple model of technological evolution. Journal of Evolutionary Economics, 33, 1519-1535.
"""

__version__ = "0.1.0"
__author__ = "TAP Project"

from .core.tap_model import TAPModel
from .core.raf_analyzer import RAFAnalyzer
from .core.network import Network

__all__ = ["TAPModel", "RAFAnalyzer", "Network"]
