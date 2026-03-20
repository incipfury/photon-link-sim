"""Photonic Link Simulator - RF-over-fiber link analysis tool."""

__version__ = "1.0.0"
__author__ = "Ask Sage"
__description__ = "A comprehensive photonic/RF-over-fiber link simulator with interactive GUI"

from .simulator import (
    PhotonicLinkEngine,
    LaserParameters,
    ModulatorParameters,
    FiberParameters,
    PhotodetectorParameters,
    RFParameters,
    SystemParameters,
    SimulationResults,
)

__all__ = [
    "PhotonicLinkEngine",
    "LaserParameters",
    "ModulatorParameters",
    "FiberParameters",
    "PhotodetectorParameters",
    "RFParameters",
    "SystemParameters",
    "SimulationResults",
]
