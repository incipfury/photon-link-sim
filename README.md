# Photonic Link Simulator

A comprehensive Python application for simulating and analyzing RF-over-fiber photonic links with an interactive GUI.

## Features

### Core Simulation Capabilities
- **Direct & External Modulation**: Support for both direct modulation and Mach-Zehnder (MZM) external modulation
- **Comprehensive Analysis**:
  - Link gain and noise figure calculations
  - SFDR (Spurious-Free Dynamic Range) for 2nd and 3rd order
  - SNR and CDR (Carrier-to-Distortion Ratio) metrics
  - Full noise analysis (RIN, Shot, Thermal, ASE)
  - Frequency response modeling with chromatic dispersion effects
  - IMD2/IMD3 distortion analysis
  - Time-domain waveform simulation

### User Interface
- Interactive GUI with customizable parameters
- Real-time simulation with instant results
- Light/Dark mode themes with modern aesthetics
- Multiple visualization tabs
- Interactive plots with zoom, pan, and save capabilities

### Data Management
- Save individual plots (PNG, PDF, SVG)
- Export complete result sets (plots + CSV data)
- Configuration save/load (JSON format)
- CSV export of simulation data

## Installation

```bash
pip install -r requirements.txt
python -m photon_link_sim.main
```

## Quick Start

```python
from photon_link_sim import PhotonicLinkEngine

engine = PhotonicLinkEngine()
engine.laser.wavelength_nm = 1550.0
engine.laser.power_mW = 10.0
engine.fiber.length_km = 20.0

results = engine.run_full_simulation()
print(f"Link Gain: {results.link_gain_dB:.2f} dB")
print(f"SNR: {results.snr_dB:.2f} dB")
```

## Architecture

- **simulator.py**: Core engine and data classes
- **ui.py**: GUI application and theme management
- **main.py**: Entry point

## Dependencies

- numpy >= 1.21.0
- scipy >= 1.7.0
- matplotlib >= 3.4.0
- customtkinter >= 5.0.0
- Pillow >= 8.3.0

## Features

### Modulation Schemes
- Direct Modulation
- Mach-Zehnder Modulator (MZM)

### Calculations
- Link Gain (dB)
- Noise Figure (dB)
- SNR (dB)
- SFDR 2nd/3rd order
- CDR 2nd/3rd order
- Frequency Response
- Noise Spectrum Analysis
- Time-Domain Waveforms

### Export Formats
- PNG, PDF, SVG plots
- CSV data files
- JSON configurations
- Text summaries

## Usage

Adjust parameters in the GUI and click "RUN SIMULATION" to compute:
- Link Performance metrics
- Optical Path characteristics
- Dynamic Range (SFDR)
- Noise Floor analysis

All results can be saved individually or as a complete report set.
