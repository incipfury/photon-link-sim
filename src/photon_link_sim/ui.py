"""
============================================================================
PHOTONIC LINK SIMULATOR - GUI Application
============================================================================
Interactive GUI for the photonic link simulator with theme support.

Contains:
- ThemeManager - Theme configuration (Light/Dark)
- PhotonicLinkSimulatorApp - Main GUI application
============================================================================
"""

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import json
import os
import csv
from datetime import datetime
from typing import Dict, Tuple, Any

from .simulator import PhotonicLinkEngine, SimulationResults


# =============================================================================
# THEME CONFIGURATION
# =============================================================================

class ThemeManager:
    """Manages Light Modern and Dark mode themes."""

    LIGHT = {
        'name': 'Light Modern',
        'bg': '#F5F7FA',
        'surface': '#FFFFFF',
        'surface_alt': '#EEF1F5',
        'primary': '#4A90D9',
        'primary_hover': '#357ABD',
        'secondary': '#6C757D',
        'accent': '#28A745',
        'danger': '#DC3545',
        'warning': '#FFC107',
        'text': '#2C3E50',
        'text_secondary': '#6C757D',
        'text_muted': '#ADB5BD',
        'border': '#DEE2E6',
        'input_bg': '#FFFFFF',
        'input_border': '#CED4DA',
        'header_bg': '#4A90D9',
        'header_text': '#FFFFFF',
        'sidebar_bg': '#F0F2F5',
        'tab_selected': '#4A90D9',
        'tab_unselected': '#E9ECEF',
        'plot_bg': '#FFFFFF',
        'plot_face': '#FAFBFC',
        'plot_grid': '#E9ECEF',
        'plot_text': '#2C3E50',
        'plot_colors': ['#4A90D9', '#E74C3C', '#2ECC71', '#F39C12',
                        '#9B59B6', '#1ABC9C', '#E67E22', '#3498DB'],
        'scrollbar': '#CED4DA',
        'shadow': '#00000010',
        'ctk_mode': 'light'
    }

    DARK = {
        'name': 'Dark Mode',
        'bg': '#1A1D23',
        'surface': '#2D3139',
        'surface_alt': '#363B44',
        'primary': '#5B9FE6',
        'primary_hover': '#4A8BD4',
        'secondary': '#8E99A4',
        'accent': '#4CAF50',
        'danger': '#F44336',
        'warning': '#FFB300',
        'text': '#E8EAED',
        'text_secondary': '#9AA0A6',
        'text_muted': '#5F6368',
        'border': '#3C4043',
        'input_bg': '#2D3139',
        'input_border': '#5F6368',
        'header_bg': '#2D3139',
        'header_text': '#E8EAED',
        'sidebar_bg': '#22252B',
        'tab_selected': '#5B9FE6',
        'tab_unselected': '#363B44',
        'plot_bg': '#1A1D23',
        'plot_face': '#2D3139',
        'plot_grid': '#3C4043',
        'plot_text': '#E8EAED',
        'plot_colors': ['#5B9FE6', '#EF5350', '#66BB6A', '#FFA726',
                        '#AB47BC', '#26C6DA', '#FF7043', '#42A5F5'],
        'scrollbar': '#5F6368',
        'shadow': '#00000040',
        'ctk_mode': 'dark'
    }

    def __init__(self):
        self.current = self.LIGHT.copy()
        self.is_dark = False

    def toggle(self):
        self.is_dark = not self.is_dark
        self.current = self.DARK.copy() if self.is_dark else self.LIGHT.copy()
        return self.current

    def get_matplotlib_style(self) -> dict:
        t = self.current
        return {
            'figure.facecolor': t['plot_face'],
            'axes.facecolor': t['plot_bg'],
            'axes.edgecolor': t['border'],
            'axes.labelcolor': t['plot_text'],
            'text.color': t['plot_text'],
            'xtick.color': t['plot_text'],
            'ytick.color': t['plot_text'],
            'grid.color': t['plot_grid'],
            'grid.alpha': 0.7,
            'legend.facecolor': t['surface'],
            'legend.edgecolor': t['border'],
        }


# =============================================================================
# MAIN APPLICATION GUI
# =============================================================================

class PhotonicLinkSimulatorApp:
    """Main application class with comprehensive UI."""

    def __init__(self):
        self.engine = PhotonicLinkEngine()
        self.theme = ThemeManager()
        self.results: Optional[SimulationResults] = None
        self.figures = {}  # Store figure references for saving

        # Initialize main window
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.root = ctk.CTk()
        self.root.title("Photonic Link Simulator")
        self.root.geometry("1600x950")
        self.root.minsize(1200, 750)

        # Parameter entry variables
        self.param_vars = {}

        self._build_ui()
        self._apply_theme()

    def _build_ui(self):
        """Build the complete user interface."""
        t = self.theme.current

        # ── Top Header Bar ──
        self.header_frame = ctk.CTkFrame(self.root, height=56, corner_radius=0)
        self.header_frame.pack(fill="x", side="top")
        self.header_frame.pack_propagate(False)

        self.title_label = ctk.CTkLabel(
            self.header_frame, text="⚡ Photonic Link Simulator",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.title_label.pack(side="left", padx=20)

        # Theme toggle button
        self.theme_btn = ctk.CTkButton(
            self.header_frame, text="🌙 Dark Mode", width=130,
            command=self._toggle_theme, corner_radius=20,
            font=ctk.CTkFont(size=13)
        )
        self.theme_btn.pack(side="right", padx=20)

        # Save All button
        self.save_all_btn = ctk.CTkButton(
            self.header_frame, text="💾 Save All Results", width=150,
            command=self._save_all_results, corner_radius=20,
            font=ctk.CTkFont(size=13)
        )
        self.save_all_btn.pack(side="right", padx=5)

        # Load/Save config
        self.load_cfg_btn = ctk.CTkButton(
            self.header_frame, text="📂 Load Config", width=120,
            command=self._load_config, corner_radius=20,
            font=ctk.CTkFont(size=13)
        )
        self.load_cfg_btn.pack(side="right", padx=5)

        self.save_cfg_btn = ctk.CTkButton(
            self.header_frame, text="📋 Save Config", width=120,
            command=self._save_config, corner_radius=20,
            font=ctk.CTkFont(size=13)
        )
        self.save_cfg_btn.pack(side="right", padx=5)

        # ── Main Content Area ──
        self.main_paned = ctk.CTkFrame(self.root)
        self.main_paned.pack(fill="both", expand=True, padx=0, pady=0)

        # Left panel - Parameters (scrollable)
        self.left_panel = ctk.CTkFrame(self.main_paned, width=380, corner_radius=0)
        self.left_panel.pack(side="left", fill="y", padx=0, pady=0)
        self.left_panel.pack_propagate(False)

        # Scrollable frame for parameters
        self.param_scroll = ctk.CTkScrollableFrame(
            self.left_panel, width=360, corner_radius=0
        )
        self.param_scroll.pack(fill="both", expand=True, padx=0, pady=0)

        self._build_parameter_panels()

        # Run Simulation button
        self.run_btn = ctk.CTkButton(
            self.left_panel, text="▶  RUN SIMULATION", height=48,
            command=self._run_simulation, corner_radius=8,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.run_btn.pack(fill="x", padx=15, pady=10)

        # Right panel - Results
        self.right_panel = ctk.CTkFrame(self.main_paned, corner_radius=0)
        self.right_panel.pack(side="right", fill="both", expand=True, padx=0, pady=0)

        self._build_results_panel()

    def _build_parameter_panels(self):
        """Build all parameter input panels."""
        # ── Laser Parameters ──
        self._add_section_header("🔴 Laser Source")
        laser_params = [
            ("Wavelength (nm)", "laser_wavelength_nm", 1550.0, 800, 2000),
            ("Power (mW)", "laser_power_mW", 10.0, 0.1, 200),
            ("RIN (dB/Hz)", "laser_rin_dBHz", -160.0, -180, -100),
            ("Linewidth (MHz)", "laser_linewidth_MHz", 1.0, 0.001, 100),
            ("Bias Current (mA)", "laser_bias_current_mA", 30.0, 0, 500),
            ("Threshold Current (mA)", "laser_threshold_current_mA", 10.0, 0, 100),
            ("Slope Efficiency (W/A)", "laser_slope_efficiency_WA", 0.25, 0.01, 1.0),
        ]
        for label, key, default, lo, hi in laser_params:
            self._add_param_entry(label, key, default, lo, hi)

        # ── Modulator Parameters ──
        self._add_section_header("📡 Modulator")
        # Modulation type selector
        mod_frame = ctk.CTkFrame(self.param_scroll, corner_radius=6)
        mod_frame.pack(fill="x", padx=10, pady=2)
        ctk.CTkLabel(mod_frame, text="Type:", font=ctk.CTkFont(size=12)).pack(side="left", padx=8)
        self.mod_type_var = ctk.StringVar(value="MZM")
        self.mod_type_menu = ctk.CTkSegmentedButton(
            mod_frame, values=["MZM", "Direct"],
            variable=self.mod_type_var, command=self._on_mod_type_change
        )
        self.mod_type_menu.pack(side="right", padx=8, pady=5)

        mod_params = [
            ("Vπ (V)", "mod_vpi_V", 4.0, 0.5, 20),
            ("Bias Point (×Vπ)", "mod_bias_point", 0.5, 0, 1.0),
            ("Insertion Loss (dB)", "mod_insertion_loss_dB", 4.0, 0, 15),
            ("Extinction Ratio (dB)", "mod_extinction_ratio_dB", 25.0, 10, 50),
            ("Bandwidth (GHz)", "mod_bandwidth_GHz", 20.0, 1, 100),
            ("Chirp Parameter", "mod_chirp_parameter", 0.0, -1, 1),
        ]
        for label, key, default, lo, hi in mod_params:
            self._add_param_entry(label, key, default, lo, hi)

        # ── Fiber Parameters ──
        self._add_section_header("🔵 Optical Fiber")
        fiber_params = [
            ("Length (km)", "fiber_length_km", 10.0, 0, 200),
            ("Attenuation (dB/km)", "fiber_attenuation_dBkm", 0.2, 0, 5),
            ("Dispersion (ps/nm·km)", "fiber_dispersion_ps_nm_km", 17.0, -100, 100),
            ("Disp. Slope (ps/nm²·km)", "fiber_dispersion_slope", 0.08, 0, 1),
            ("Eff. Area (μm²)", "fiber_effective_area_um2", 80.0, 10, 200),
            ("PMD (ps/√km)", "fiber_pmd_ps_sqrtkm", 0.1, 0, 2),
        ]
        for label, key, default, lo, hi in fiber_params:
            self._add_param_entry(label, key, default, lo, hi)

        # ── Photodetector Parameters ──
        self._add_section_header("📷 Photodetector")
        det_params = [
            ("Responsivity (A/W)", "det_responsivity_AW", 0.9, 0.1, 1.5),
            ("Dark Current (nA)", "det_dark_current_nA", 5.0, 0, 1000),
            ("Bandwidth (GHz)", "det_bandwidth_GHz", 25.0, 1, 100),
            ("Load Resistance (Ω)", "det_load_resistance_ohm", 50.0, 10, 10000),
            ("Temperature (K)", "det_temperature_K", 290.0, 77, 400),
            ("Capacitance (pF)", "det_capacitance_pF", 0.5, 0.01, 10),
        ]
        for label, key, default, lo, hi in det_params:
            self._add_param_entry(label, key, default, lo, hi)

        # ── RF Parameters ──
        self._add_section_header("📻 RF Signal")
        rf_params = [
            ("Frequency (GHz)", "rf_frequency_GHz", 1.0, 0.001, 100),
            ("Input Power (dBm)", "rf_input_power_dBm", 0.0, -40, 30),
            ("Impedance (Ω)", "rf_impedance_ohm", 50.0, 10, 600),
            ("Meas. Bandwidth (MHz)", "rf_bandwidth_MHz", 1.0, 0.001, 1000),
            ("Sweep Start (GHz)", "rf_freq_start_GHz", 0.1, 0.001, 50),
            ("Sweep Stop (GHz)", "rf_freq_stop_GHz", 20.0, 1, 100),
            ("Freq. Points", "rf_num_freq_points", 500, 50, 5000),
        ]
        for label, key, default, lo, hi in rf_params:
            self._add_param_entry(label, key, default, lo, hi)

        # ── System Parameters ──
        self._add_section_header("⚙️ System")
        sys_params = [
            ("Num. EDFAs", "sys_num_amplifiers", 0, 0, 10),
            ("EDFA Gain (dB)", "sys_edfa_gain_dB", 20.0, 0, 40),
            ("EDFA NF (dB)", "sys_edfa_nf_dB", 5.0, 3, 10),
            ("Opt. Filter BW (GHz)", "sys_optical_filter_bw_GHz", 100.0, 1, 1000),
            ("Connector Loss (dB)", "sys_connector_loss_dB", 0.5, 0, 3),
            ("Num. Connectors", "sys_num_connectors", 4, 0, 20),
            ("Splice Loss (dB)", "sys_splice_loss_dB", 0.1, 0, 1),
            ("Num. Splices", "sys_num_splices", 2, 0, 50),
        ]
        for label, key, default, lo, hi in sys_params:
            self._add_param_entry(label, key, default, lo, hi)

    def _add_section_header(self, text: str):
        """Add a styled section header."""
        header = ctk.CTkLabel(
            self.param_scroll, text=text,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        header.pack(fill="x", padx=12, pady=(12, 4))

        sep = ctk.CTkFrame(self.param_scroll, height=2, corner_radius=1)
        sep.pack(fill="x", padx=12, pady=(0, 6))

    def _add_param_entry(self, label: str, key: str, default, lo, hi):
        """Add a parameter entry row."""
        frame = ctk.CTkFrame(self.param_scroll, corner_radius=4, height=36)
        frame.pack(fill="x", padx=10, pady=1)

        lbl = ctk.CTkLabel(frame, text=label, font=ctk.CTkFont(size=11.5), anchor="w")
        lbl.pack(side="left", padx=8, fill="x", expand=True)

        var = ctk.StringVar(value=str(default))
        entry = ctk.CTkEntry(frame, textvariable=var, width=90,
                            font=ctk.CTkFont(size=11.5), justify="right",
                            corner_radius=4)
        entry.pack(side="right", padx=8, pady=3)

        self.param_vars[key] = {
            'var': var,
            'default': default,
            'lo': lo,
            'hi': hi,
            'entry': entry,
            'label': lbl
        }

    def _build_results_panel(self):
        """Build the results display panel with tabs."""
        # Results tab view
        self.results_tabs = ctk.CTkTabview(self.right_panel, corner_radius=8)
        self.results_tabs.pack(fill="both", expand=True, padx=8, pady=8)

        # Create tabs
        tab_names = [
            "📊 Summary", "📈 Frequency Response", "🔊 Noise Analysis",
            "📐 SFDR", "⏱ Time Domain", "📋 Data Table"
        ]
        self.tab_frames = {}
        for name in tab_names:
            tab = self.results_tabs.add(name)
            self.tab_frames[name] = tab

        # Build each tab
        self._build_summary_tab()
        self._build_freq_response_tab()
        self._build_noise_tab()
        self._build_sfdr_tab()
        self._build_time_domain_tab()
        self._build_data_table_tab()

    def _build_summary_tab(self):
        """Build the summary results tab."""
        tab = self.tab_frames["📊 Summary"]

        self.summary_frame = ctk.CTkScrollableFrame(tab, corner_radius=6)
        self.summary_frame.pack(fill="both", expand=True, padx=5, pady=5)

        # Placeholder label
        self.summary_placeholder = ctk.CTkLabel(
            self.summary_frame,
            text="Click 'RUN SIMULATION' to see results",
            font=ctk.CTkFont(size=16),
        )
        self.summary_placeholder.pack(expand=True, pady=100)

        self.summary_widgets = []

    def _create_plot_tab(self, tab) -> Tuple[Figure, Any, ctk.CTkFrame]:
        """Create a matplotlib figure embedded in a tab with save button."""
        toolbar_frame = ctk.CTkFrame(tab, height=40, corner_radius=0)
        toolbar_frame.pack(fill="x", side="top")

        fig = Figure(figsize=(10, 6), dpi=100)
        canvas = FigureCanvasTkAgg(fig, master=tab)
        canvas.get_tk_widget().pack(fill="both", expand=True)

        # Add matplotlib navigation toolbar
        nav_toolbar = NavigationToolbar2Tk(canvas, toolbar_frame)
        nav_toolbar.update()

        # Save individual plot button
        save_btn = ctk.CTkButton(
            toolbar_frame, text="💾 Save Plot", width=100,
            corner_radius=15, font=ctk.CTkFont(size=12),
            command=lambda f=fig: self._save_individual_plot(f)
        )
        save_btn.pack(side="right", padx=10, pady=5)

        return fig, canvas, toolbar_frame

    def _build_freq_response_tab(self):
        """Build frequency response plot tab."""
        tab = self.tab_frames["📈 Frequency Response"]
        self.freq_fig, self.freq_canvas, self.freq_toolbar = self._create_plot_tab(tab)

    def _build_noise_tab(self):
        """Build noise analysis plot tab."""
        tab = self.tab_frames["🔊 Noise Analysis"]
        self.noise_fig, self.noise_canvas, self.noise_toolbar = self._create_plot_tab(tab)

    def _build_sfdr_tab(self):
        """Build SFDR plot tab."""
        tab = self.tab_frames["📐 SFDR"]
        self.sfdr_fig, self.sfdr_canvas, self.sfdr_toolbar = self._create_plot_tab(tab)

    def _build_time_domain_tab(self):
        """Build time domain plot tab."""
        tab = self.tab_frames["⏱ Time Domain"]
        self.td_fig, self.td_canvas, self.td_toolbar = self._create_plot_tab(tab)

    def _build_data_table_tab(self):
        """Build data table tab for CSV export."""
        tab = self.tab_frames["📋 Data Table"]

        btn_frame = ctk.CTkFrame(tab, height=40, corner_radius=0)
        btn_frame.pack(fill="x", side="top")

        self.export_csv_btn = ctk.CTkButton(
            btn_frame, text="📥 Export CSV", width=120,
            corner_radius=15, font=ctk.CTkFont(size=12),
            command=self._export_csv
        )
        self.export_csv_btn.pack(side="right", padx=10, pady=5)

        self.data_text = ctk.CTkTextbox(tab, font=ctk.CTkFont(family="Courier", size=11),
                                       corner_radius=6)
        self.data_text.pack(fill="both", expand=True, padx=5, pady=5)
        self.data_text.insert("1.0", "Run simulation to generate data table...")

    # =========================================================================
    # PARAMETER SYNC
    # =========================================================================

    def _sync_params_to_engine(self):
        """Read all UI parameter values and update the engine."""
        def get_val(key, dtype=float):
            try:
                return dtype(self.param_vars[key]['var'].get())
            except (ValueError, KeyError):
                return self.param_vars[key]['default']

        e = self.engine
        # Laser
        e.laser.wavelength_nm = get_val("laser_wavelength_nm")
        e.laser.power_mW = get_val("laser_power_mW")
        e.laser.rin_dBHz = get_val("laser_rin_dBHz")
        e.laser.linewidth_MHz = get_val("laser_linewidth_MHz")
        e.laser.bias_current_mA = get_val("laser_bias_current_mA")
        e.laser.threshold_current_mA = get_val("laser_threshold_current_mA")
        e.laser.slope_efficiency_WA = get_val("laser_slope_efficiency_WA")

        # Modulator
        e.modulator.mod_type = self.mod_type_var.get()
        e.modulator.vpi_V = get_val("mod_vpi_V")
        e.modulator.bias_point = get_val("mod_bias_point")
        e.modulator.insertion_loss_dB = get_val("mod_insertion_loss_dB")
        e.modulator.extinction_ratio_dB = get_val("mod_extinction_ratio_dB")
        e.modulator.bandwidth_GHz = get_val("mod_bandwidth_GHz")
        e.modulator.chirp_parameter = get_val("mod_chirp_parameter")

        # Fiber
        e.fiber.length_km = get_val("fiber_length_km")
        e.fiber.attenuation_dBkm = get_val("fiber_attenuation_dBkm")
        e.fiber.dispersion_ps_nm_km = get_val("fiber_dispersion_ps_nm_km")
        e.fiber.dispersion_slope = get_val("fiber_dispersion_slope")
        e.fiber.effective_area_um2 = get_val("fiber_effective_area_um2")
        e.fiber.pmd_ps_sqrtkm = get_val("fiber_pmd_ps_sqrtkm")

        # Detector
        e.detector.responsivity_AW = get_val("det_responsivity_AW")
        e.detector.dark_current_nA = get_val("det_dark_current_nA")
        e.detector.bandwidth_GHz = get_val("det_bandwidth_GHz")
        e.detector.load_resistance_ohm = get_val("det_load_resistance_ohm")
        e.detector.temperature_K = get_val("det_temperature_K")
        e.detector.capacitance_pF = get_val("det_capacitance_pF")

        # RF
        e.rf.frequency_GHz = get_val("rf_frequency_GHz")
        e.rf.input_power_dBm = get_val("rf_input_power_dBm")
        e.rf.impedance_ohm = get_val("rf_impedance_ohm")
        e.rf.bandwidth_MHz = get_val("rf_bandwidth_MHz")
        e.rf.freq_start_GHz = get_val("rf_freq_start_GHz")
        e.rf.freq_stop_GHz = get_val("rf_freq_stop_GHz")
        e.rf.num_freq_points = get_val("rf_num_freq_points", int)

        # System
        e.system.num_amplifiers = get_val("sys_num_amplifiers", int)
        e.system.edfa_gain_dB = get_val("sys_edfa_gain_dB")
        e.system.edfa_nf_dB = get_val("sys_edfa_nf_dB")
        e.system.optical_filter_bw_GHz = get_val("sys_optical_filter_bw_GHz")
        e.system.connector_loss_dB = get_val("sys_connector_loss_dB")
        e.system.num_connectors = get_val("sys_num_connectors", int)
        e.system.splice_loss_dB = get_val("sys_splice_loss_dB")
        e.system.num_splices = get_val("sys_num_splices", int)

    def _on_mod_type_change(self, value):
        """Handle modulation type change."""
        pass  # Parameters auto-sync on simulation run

    # =========================================================================
    # SIMULATION EXECUTION
    # =========================================================================

    def _run_simulation(self):
        """Execute the full simulation and update all displays."""
        try:
            self._sync_params_to_engine()
            self.results = self.engine.run_full_simulation()
            self._update_summary()
            self._update_freq_response_plot()
            self._update_noise_plot()
            self._update_sfdr_plot()
            self._update_time_domain_plot()
            self._update_data_table()
            self.results_tabs.set("📊 Summary")
        except Exception as ex:
            messagebox.showerror("Simulation Error", f"An error occurred:\n{str(ex)}")
            import traceback
            traceback.print_exc()

    def _update_summary(self):
        """Update the summary results display."""
        # Clear existing widgets
        for w in self.summary_widgets:
            w.destroy()
        self.summary_widgets.clear()
        if hasattr(self, 'summary_placeholder') and self.summary_placeholder.winfo_exists():
            self.summary_placeholder.destroy()

        r = self.results
        t = self.theme.current

        # Create result cards
        sections = [
            ("🔗 Link Performance", [
                ("Link Gain", f"{r.link_gain_dB:.2f} dB"),
                ("Noise Figure", f"{r.noise_figure_dB:.2f} dB"),
                ("SNR", f"{r.snr_dB:.2f} dB"),
                ("Output RF Power", f"{r.output_rf_power_dBm:.2f} dBm"),
            ]),
            ("📡 Optical Path", [
                ("Total Optical Loss", f"{r.total_optical_loss_dB:.2f} dB"),
                ("Received Optical Power", f"{r.received_optical_power_dBm:.2f} dBm"),
                ("Photocurrent", f"{r.photocurrent_mA:.4f} mA"),
                ("Modulation Type", self.engine.modulator.mod_type),
            ]),
            ("📐 Dynamic Range", [
                ("SFDR (2nd order)", f"{r.sfdr_2_dBHz23:.2f} dB·Hz^(1/2)"),
                ("SFDR (3rd order)", f"{r.sfdr_3_dBHz23:.2f} dB·Hz^(2/3)"),
                ("CDR (2nd order)", f"{r.cdr_2_dB:.2f} dB"),
                ("CDR (3rd order)", f"{r.cdr_3_dB:.2f} dB"),
            ]),
            ("🔊 Noise Floor (PSD)", [
                ("RIN Noise", f"{r.rin_noise_dBmHz:.2f} dBm/Hz"),
                ("Shot Noise", f"{r.shot_noise_dBmHz:.2f} dBm/Hz"),
                ("Thermal Noise", f"{r.thermal_noise_dBmHz:.2f} dBm/Hz"),
                ("Total Noise", f"{r.total_noise_dBmHz:.2f} dBm/Hz"),
            ]),
        ]

        for section_title, items in sections:
            card = ctk.CTkFrame(self.summary_frame, corner_radius=10)
            card.pack(fill="x", padx=10, pady=6)
            self.summary_widgets.append(card)

            header = ctk.CTkLabel(card, text=section_title,
                                 font=ctk.CTkFont(size=15, weight="bold"),
                                 anchor="w")
            header.pack(fill="x", padx=15, pady=(10, 5))

            for name, value in items:
                row = ctk.CTkFrame(card, corner_radius=4, fg_color="transparent")
                row.pack(fill="x", padx=15, pady=1)

                ctk.CTkLabel(row, text=name, font=ctk.CTkFont(size=12),
                           anchor="w").pack(side="left", fill="x", expand=True)
                ctk.CTkLabel(row, text=value,
                           font=ctk.CTkFont(size=12, weight="bold"),
                           anchor="e").pack(side="right")

    def _get_plot_style(self):
        """Get current matplotlib style parameters."""
        return self.theme.get_matplotlib_style()

    def _update_freq_response_plot(self):
        """Update frequency response plot."""
        r = self.results
        t = self.theme.current
        style = self._get_plot_style()

        fig = self.freq_fig
        fig.clear()

        with plt.rc_context(style):
            ax = fig.add_subplot(111)
            ax.plot(r.frequencies_GHz, r.freq_response_dB,
                   color=t['plot_colors'][0], linewidth=2, label='Link Response')

            # Add -3dB line
            max_gain = np.max(r.freq_response_dB)
            ax.axhline(y=max_gain - 3, color=t['plot_colors'][1],
                      linestyle='--', alpha=0.7, label='-3 dB')

            ax.set_xlabel('Frequency (GHz)', fontsize=12)
            ax.set_ylabel('Response (dB)', fontsize=12)
            ax.set_title('Link Frequency Response', fontsize=14, fontweight='bold')
            ax.legend(fontsize=10)
            ax.grid(True, alpha=0.3)
            ax.set_facecolor(t['plot_bg'])
            fig.set_facecolor(t['plot_face'])
            fig.tight_layout()

        self.freq_canvas.draw()
        self.figures['freq_response'] = fig

    def _update_noise_plot(self):
        """Update noise analysis plot."""
        r = self.results
        t = self.theme.current
        style = self._get_plot_style()

        fig = self.noise_fig
        fig.clear()

        with plt.rc_context(style):
            ax = fig.add_subplot(111)

            ax.plot(r.frequencies_GHz, r.rin_noise_spectrum,
                   color=t['plot_colors'][0], linewidth=1.5, label='RIN Noise')
            ax.plot(r.frequencies_GHz, r.shot_noise_spectrum,
                   color=t['plot_colors'][1], linewidth=1.5, label='Shot Noise')
            ax.plot(r.frequencies_GHz, r.thermal_noise_spectrum,
                   color=t['plot_colors'][2], linewidth=1.5, label='Thermal Noise')
            ax.plot(r.frequencies_GHz, r.total_noise_spectrum,
                   color=t['plot_colors'][3], linewidth=2.5, label='Total Noise',
                   linestyle='-')

            ax.set_xlabel('Frequency (GHz)', fontsize=12)
            ax.set_ylabel('Noise PSD (dBm/Hz)', fontsize=12)
            ax.set_title('Noise Power Spectral Density', fontsize=14, fontweight='bold')
            ax.legend(fontsize=10)
            ax.grid(True, alpha=0.3)
            ax.set_facecolor(t['plot_bg'])
            fig.set_facecolor(t['plot_face'])
            fig.tight_layout()

        self.noise_canvas.draw()
        self.figures['noise_analysis'] = fig

    def _update_sfdr_plot(self):
        """Update SFDR plot."""
        r = self.results
        t = self.theme.current
        style = self._get_plot_style()

        fig = self.sfdr_fig
        fig.clear()

        with plt.rc_context(style):
            ax = fig.add_subplot(111)

            ax.plot(r.input_power_sweep_dBm, r.fundamental_output_dBm,
                   color=t['plot_colors'][0], linewidth=2, label='Fundamental')
            ax.plot(r.input_power_sweep_dBm, r.imd2_output_dBm,
                   color=t['plot_colors'][1], linewidth=1.5, linestyle='--',
                   label='IMD2')
            ax.plot(r.input_power_sweep_dBm, r.imd3_output_dBm,
                   color=t['plot_colors'][2], linewidth=1.5, linestyle='-.',
                   label='IMD3')
            ax.plot(r.input_power_sweep_dBm, r.noise_floor_dBm,
                   color=t['plot_colors'][3], linewidth=1.5, linestyle=':',
                   label='Noise Floor')

            ax.set_xlabel('Input RF Power (dBm)', fontsize=12)
            ax.set_ylabel('Output Power (dBm)', fontsize=12)
            ax.set_title('SFDR Analysis', fontsize=14, fontweight='bold')
            ax.legend(fontsize=10)
            ax.grid(True, alpha=0.3)
            ax.set_ylim(bottom=-200)
            ax.set_facecolor(t['plot_bg'])
            fig.set_facecolor(t['plot_face'])
            fig.tight_layout()

        self.sfdr_canvas.draw()
        self.figures['sfdr'] = fig

    def _update_time_domain_plot(self):
        """Update time domain plot."""
        r = self.results
        t = self.theme.current
        style = self._get_plot_style()

        fig = self.td_fig
        fig.clear()

        with plt.rc_context(style):
            ax1 = fig.add_subplot(311)
            ax1.plot(r.time_ns, r.input_signal * 1e3,
                    color=t['plot_colors'][0], linewidth=1.5)
            ax1.set_ylabel('Input (mV)', fontsize=10)
            ax1.set_title('Time Domain Waveforms', fontsize=14, fontweight='bold')
            ax1.grid(True, alpha=0.3)
            ax1.set_facecolor(t['plot_bg'])

            ax2 = fig.add_subplot(312)
            ax2.plot(r.time_ns, r.optical_power_waveform,
                    color=t['plot_colors'][1], linewidth=1.5)
            ax2.set_ylabel('Optical (mW)', fontsize=10)
            ax2.grid(True, alpha=0.3)
            ax2.set_facecolor(t['plot_bg'])

            ax3 = fig.add_subplot(313)
            ax3.plot(r.time_ns, r.output_signal * 1e3,
                    color=t['plot_colors'][2], linewidth=1.5)
            ax3.set_xlabel('Time (ns)', fontsize=10)
            ax3.set_ylabel('Output (mV)', fontsize=10)
            ax3.grid(True, alpha=0.3)
            ax3.set_facecolor(t['plot_bg'])

            fig.set_facecolor(t['plot_face'])
            fig.tight_layout()

        self.td_canvas.draw()
        self.figures['time_domain'] = fig

    def _update_data_table(self):
        """Update the data table text display."""
        r = self.results
        self.data_text.delete("1.0", "end")

        lines = []
        lines.append("=" * 70)
        lines.append("PHOTONIC LINK SIMULATION RESULTS")
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"{'Parameter':<40} {'Value':>20}")
        lines.append("-" * 62)
        lines.append(f"{'Modulation Type':<40} {self.engine.modulator.mod_type:>20}")
        lines.append(f"{'Link Gain (dB)':<40} {r.link_gain_dB:>20.3f}")
        lines.append(f"{'Noise Figure (dB)':<40} {r.noise_figure_dB:>20.3f}")
        lines.append(f"{'SNR (dB)':<40} {r.snr_dB:>20.3f}")
        lines.append(f"{'SFDR 2nd (dB·Hz^1/2)':<40} {r.sfdr_2_dBHz23:>20.3f}")
        lines.append(f"{'SFDR 3rd (dB·Hz^2/3)':<40} {r.sfdr_3_dBHz23:>20.3f}")
        lines.append(f"{'CDR 2nd (dB)':<40} {r.cdr_2_dB:>20.3f}")
        lines.append(f"{'CDR 3rd (dB)':<40} {r.cdr_3_dB:>20.3f}")
        lines.append(f"{'Total Optical Loss (dB)':<40} {r.total_optical_loss_dB:>20.3f}")
        lines.append(f"{'Received Optical Power (dBm)':<40} {r.received_optical_power_dBm:>20.3f}")
        lines.append(f"{'Photocurrent (mA)':<40} {r.photocurrent_mA:>20.6f}")
        lines.append(f"{'Output RF Power (dBm)':<40} {r.output_rf_power_dBm:>20.3f}")
        lines.append("")
        lines.append(f"{'RIN Noise PSD (dBm/Hz)':<40} {r.rin_noise_dBmHz:>20.3f}")
        lines.append(f"{'Shot Noise PSD (dBm/Hz)':<40} {r.shot_noise_dBmHz:>20.3f}")
        lines.append(f"{'Thermal Noise PSD (dBm/Hz)':<40} {r.thermal_noise_dBmHz:>20.3f}")
        lines.append(f"{'Total Noise PSD (dBm/Hz)':<40} {r.total_noise_dBmHz:>20.3f}")
        lines.append("")
        lines.append("=" * 70)
        lines.append("INPUT PARAMETERS")
        lines.append("=" * 70)
        lines.append(f"{'Laser Wavelength (nm)':<40} {self.engine.laser.wavelength_nm:>20.1f}")
        lines.append(f"{'Laser Power (mW)':<40} {self.engine.laser.power_mW:>20.2f}")
        lines.append(f"{'Laser RIN (dB/Hz)':<40} {self.engine.laser.rin_dBHz:>20.1f}")
        lines.append(f"{'Modulator Vpi (V)':<40} {self.engine.modulator.vpi_V:>20.2f}")
        lines.append(f"{'Modulator Bias (xVpi)':<40} {self.engine.modulator.bias_point:>20.3f}")
        lines.append(f"{'Fiber Length (km)':<40} {self.engine.fiber.length_km:>20.1f}")
        lines.append(f"{'Fiber Attenuation (dB/km)':<40} {self.engine.fiber.attenuation_dBkm:>20.2f}")
        lines.append(f"{'Fiber Dispersion (ps/nm·km)':<40} {self.engine.fiber.dispersion_ps_nm_km:>20.1f}")
        lines.append(f"{'Detector Responsivity (A/W)':<40} {self.engine.detector.responsivity_AW:>20.2f}")
        lines.append(f"{'Detector Bandwidth (GHz)':<40} {self.engine.detector.bandwidth_GHz:>20.1f}")
        lines.append(f"{'Load Resistance (Ω)':<40} {self.engine.detector.load_resistance_ohm:>20.1f}")
        lines.append(f"{'RF Frequency (GHz)':<40} {self.engine.rf.frequency_GHz:>20.3f}")
        lines.append(f"{'RF Input Power (dBm)':<40} {self.engine.rf.input_power_dBm:>20.1f}")

        self.data_text.insert("1.0", "\n".join(lines))

    # =========================================================================
    # THEME MANAGEMENT
    # =========================================================================

    def _toggle_theme(self):
        """Toggle between light and dark mode."""
        theme = self.theme.toggle()
        if self.theme.is_dark:
            ctk.set_appearance_mode("dark")
            self.theme_btn.configure(text="☀️ Light Mode")
        else:
            ctk.set_appearance_mode("light")
            self.theme_btn.configure(text="🌙 Dark Mode")

        self._apply_theme()

        # Re-render plots if results exist
        if self.results is not None:
            self._update_freq_response_plot()
            self._update_noise_plot()
            self._update_sfdr_plot()
            self._update_time_domain_plot()

    def _apply_theme(self):
        """Apply current theme to all UI elements."""
        t = self.theme.current

        # Header
        self.header_frame.configure(fg_color=t['header_bg'])
        self.title_label.configure(text_color=t['header_text'])

        # Left panel
        self.left_panel.configure(fg_color=t['sidebar_bg'])
        self.param_scroll.configure(fg_color=t['sidebar_bg'])

        # Run button
        self.run_btn.configure(fg_color=t['accent'], hover_color=t['primary_hover'])

    # =========================================================================
    # FILE I/O
    # =========================================================================

    def _save_individual_plot(self, fig: Figure):
        """Save an individual plot to file."""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("PDF Document", "*.pdf"),
                      ("SVG Vector", "*.svg"), ("All Files", "*.*")],
            title="Save Plot"
        )
        if filepath:
            fig.savefig(filepath, dpi=300, bbox_inches='tight',
                       facecolor=fig.get_facecolor())
            messagebox.showinfo("Saved", f"Plot saved to:\n{filepath}")

    def _save_all_results(self):
        """Save all results (plots + data) to a directory."""
        if self.results is None:
            messagebox.showwarning("No Results", "Please run a simulation first.")
            return

        dirpath = filedialog.askdirectory(title="Select Output Directory")
        if not dirpath:
            return

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = os.path.join(dirpath, f"photonic_sim_{timestamp}")
        os.makedirs(output_dir, exist_ok=True)

        # Save all plots
        for name, fig in self.figures.items():
            fig.savefig(os.path.join(output_dir, f"{name}.png"),
                       dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())
            fig.savefig(os.path.join(output_dir, f"{name}.pdf"),
                       bbox_inches='tight', facecolor=fig.get_facecolor())

        # Save CSV data
        self._export_csv_to_file(os.path.join(output_dir, "simulation_data.csv"))

        # Save summary text
        with open(os.path.join(output_dir, "summary.txt"), 'w') as f:
            f.write(self.data_text.get("1.0", "end"))

        # Save configuration
        self._save_config_to_file(os.path.join(output_dir, "config.json"))

        messagebox.showinfo("Saved", f"All results saved to:\n{output_dir}")

    def _export_csv(self):
        """Export simulation data to CSV."""
        if self.results is None:
            messagebox.showwarning("No Results", "Please run a simulation first.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV File", "*.csv"), ("All Files", "*.*")],
            title="Export CSV"
        )
        if filepath:
            self._export_csv_to_file(filepath)
            messagebox.showinfo("Exported", f"Data exported to:\n{filepath}")

    def _export_csv_to_file(self, filepath: str):
        """Write CSV data to file."""
        r = self.results
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)

            # Summary section
            writer.writerow(["Photonic Link Simulation Results"])
            writer.writerow(["Generated", datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])
            writer.writerow(["Parameter", "Value", "Unit"])
            writer.writerow(["Link Gain", f"{r.link_gain_dB:.3f}", "dB"])
            writer.writerow(["Noise Figure", f"{r.noise_figure_dB:.3f}", "dB"])
            writer.writerow(["SNR", f"{r.snr_dB:.3f}", "dB"])
            writer.writerow(["SFDR 2nd", f"{r.sfdr_2_dBHz23:.3f}", "dB·Hz^(1/2)"])
            writer.writerow(["SFDR 3rd", f"{r.sfdr_3_dBHz23:.3f}", "dB·Hz^(2/3)"])
            writer.writerow(["Total Optical Loss", f"{r.total_optical_loss_dB:.3f}", "dB"])
            writer.writerow(["Received Optical Power", f"{r.received_optical_power_dBm:.3f}", "dBm"])
            writer.writerow(["Photocurrent", f"{r.photocurrent_mA:.6f}", "mA"])
            writer.writerow([])

            # Frequency response data
            writer.writerow(["Frequency Response Data"])
            writer.writerow(["Frequency (GHz)", "Response (dB)", "RIN Noise (dBm/Hz)",
                           "Shot Noise (dBm/Hz)", "Thermal Noise (dBm/Hz)",
                           "Total Noise (dBm/Hz)"])
            for i in range(len(r.frequencies_GHz)):
                writer.writerow([
                    f"{r.frequencies_GHz[i]:.4f}",
                    f"{r.freq_response_dB[i]:.4f}",
                    f"{r.rin_noise_spectrum[i]:.4f}",
                    f"{r.shot_noise_spectrum[i]:.4f}",
                    f"{r.thermal_noise_spectrum[i]:.4f}",
                    f"{r.total_noise_spectrum[i]:.4f}"
                ])

    def _save_config(self):
        """Save current configuration to JSON."""
        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON File", "*.json"), ("All Files", "*.*")],
            title="Save Configuration"
        )
        if filepath:
            self._save_config_to_file(filepath)
            messagebox.showinfo("Saved", f"Configuration saved to:\n{filepath}")

    def _save_config_to_file(self, filepath: str):
        """Write configuration to JSON file."""
        config = {}
        for key, info in self.param_vars.items():
            try:
                val = float(info['var'].get())
            except ValueError:
                val = info['var'].get()
            config[key] = val
        config['mod_type'] = self.mod_type_var.get()

        with open(filepath, 'w') as f:
            json.dump(config, f, indent=2)

    def _load_config(self):
        """Load configuration from JSON."""
        filepath = filedialog.askopenfilename(
            filetypes=[("JSON File", "*.json"), ("All Files", "*.*")],
            title="Load Configuration"
        )
        if not filepath:
            return

        try:
            with open(filepath, 'r') as f:
                config = json.load(f)

            for key, value in config.items():
                if key == 'mod_type':
                    self.mod_type_var.set(value)
                elif key in self.param_vars:
                    self.param_vars[key]['var'].set(str(value))

            messagebox.showinfo("Loaded", f"Configuration loaded from:\n{filepath}")
        except Exception as ex:
            messagebox.showerror("Error", f"Failed to load config:\n{str(ex)}")

    # =========================================================================
    # RUN
    # =========================================================================

    def run(self):
        """Start the application main loop."""
        self.root.mainloop()
