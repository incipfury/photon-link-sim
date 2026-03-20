"""
============================================================================
PHOTONIC LINK SIMULATOR - Core Simulation Engine
============================================================================
Core calculation engine for photonic/RF-over-fiber link analysis.

Contains:
- Parameter data classes (Laser, Modulator, Fiber, Detector, RF, System)
- PhotonicLinkEngine - Main simulation engine
- SimulationResults - Result container
============================================================================
"""

import numpy as np
from scipy import signal, constants
from dataclasses import dataclass, field
from typing import Dict, Tuple, Optional


# =============================================================================
# DATA CLASSES FOR PARAMETERS
# =============================================================================

@dataclass
class LaserParameters:
    """Laser source parameters."""
    wavelength_nm: float = 1550.0          # Wavelength in nm
    power_mW: float = 10.0                 # Output power in mW
    rin_dBHz: float = -160.0               # Relative Intensity Noise (dB/Hz)
    linewidth_MHz: float = 1.0             # Laser linewidth in MHz
    bias_current_mA: float = 30.0          # Bias current in mA
    threshold_current_mA: float = 10.0     # Threshold current in mA
    slope_efficiency_WA: float = 0.25      # Slope efficiency in W/A


@dataclass
class ModulatorParameters:
    """Modulator parameters."""
    mod_type: str = "MZM"                  # "Direct" or "MZM"
    vpi_V: float = 4.0                     # Vpi for MZM in Volts
    bias_point: float = 0.5                # Quadrature = 0.5 (fraction of Vpi)
    insertion_loss_dB: float = 4.0         # Insertion loss in dB
    extinction_ratio_dB: float = 25.0      # Extinction ratio in dB
    bandwidth_GHz: float = 20.0            # Modulator bandwidth in GHz
    chirp_parameter: float = 0.0           # Alpha parameter (chirp)


@dataclass
class FiberParameters:
    """Optical fiber parameters."""
    length_km: float = 10.0                # Fiber length in km
    attenuation_dBkm: float = 0.2          # Attenuation in dB/km
    dispersion_ps_nm_km: float = 17.0      # Chromatic dispersion
    dispersion_slope: float = 0.08         # Dispersion slope ps/nm^2/km
    effective_area_um2: float = 80.0       # Effective area in um^2
    n2: float = 2.6e-20                    # Nonlinear refractive index m^2/W
    pmd_ps_sqrtkm: float = 0.1             # PMD coefficient


@dataclass
class PhotodetectorParameters:
    """Photodetector parameters."""
    responsivity_AW: float = 0.9           # Responsivity in A/W
    dark_current_nA: float = 5.0           # Dark current in nA
    bandwidth_GHz: float = 25.0            # Detector bandwidth in GHz
    load_resistance_ohm: float = 50.0      # Load resistance in Ohms
    temperature_K: float = 290.0           # Temperature in Kelvin
    capacitance_pF: float = 0.5            # Junction capacitance in pF


@dataclass
class RFParameters:
    """RF signal parameters."""
    frequency_GHz: float = 1.0             # RF signal frequency in GHz
    input_power_dBm: float = 0.0           # RF input power in dBm
    impedance_ohm: float = 50.0            # System impedance in Ohms
    bandwidth_MHz: float = 1.0             # Measurement bandwidth in MHz
    freq_start_GHz: float = 0.1            # Sweep start frequency
    freq_stop_GHz: float = 20.0            # Sweep stop frequency
    num_freq_points: int = 500             # Number of frequency points
    num_tones: int = 2                     # Number of tones for IMD


@dataclass
class SystemParameters:
    """Overall system parameters."""
    num_amplifiers: int = 0                # Number of optical amplifiers
    edfa_gain_dB: float = 20.0             # EDFA gain in dB
    edfa_nf_dB: float = 5.0                # EDFA noise figure in dB
    optical_filter_bw_GHz: float = 100.0   # Optical filter bandwidth
    connector_loss_dB: float = 0.5         # Per connector loss
    num_connectors: int = 4                # Number of connectors
    splice_loss_dB: float = 0.1            # Per splice loss
    num_splices: int = 2                   # Number of splices


@dataclass
class SimulationResults:
    """Container for all simulation results."""
    # Scalar results
    link_gain_dB: float = 0.0
    noise_figure_dB: float = 0.0
    sfdr_2_dBHz23: float = 0.0
    sfdr_3_dBHz23: float = 0.0
    snr_dB: float = 0.0
    cdr_2_dB: float = 0.0
    cdr_3_dB: float = 0.0
    total_optical_loss_dB: float = 0.0
    received_optical_power_dBm: float = 0.0
    photocurrent_mA: float = 0.0
    output_rf_power_dBm: float = 0.0

    # Noise components (dBm/Hz)
    rin_noise_dBmHz: float = 0.0
    shot_noise_dBmHz: float = 0.0
    thermal_noise_dBmHz: float = 0.0
    total_noise_dBmHz: float = 0.0

    # Array results
    frequencies_GHz: np.ndarray = field(default_factory=lambda: np.array([]))
    freq_response_dB: np.ndarray = field(default_factory=lambda: np.array([]))
    rin_noise_spectrum: np.ndarray = field(default_factory=lambda: np.array([]))
    shot_noise_spectrum: np.ndarray = field(default_factory=lambda: np.array([]))
    thermal_noise_spectrum: np.ndarray = field(default_factory=lambda: np.array([]))
    total_noise_spectrum: np.ndarray = field(default_factory=lambda: np.array([]))

    # SFDR plot data
    input_power_sweep_dBm: np.ndarray = field(default_factory=lambda: np.array([]))
    fundamental_output_dBm: np.ndarray = field(default_factory=lambda: np.array([]))
    imd2_output_dBm: np.ndarray = field(default_factory=lambda: np.array([]))
    imd3_output_dBm: np.ndarray = field(default_factory=lambda: np.array([]))
    noise_floor_dBm: np.ndarray = field(default_factory=lambda: np.array([]))

    # Time domain
    time_ns: np.ndarray = field(default_factory=lambda: np.array([]))
    input_signal: np.ndarray = field(default_factory=lambda: np.array([]))
    output_signal: np.ndarray = field(default_factory=lambda: np.array([]))
    optical_power_waveform: np.ndarray = field(default_factory=lambda: np.array([]))


# =============================================================================
# PHOTONIC LINK ENGINE
# =============================================================================

class PhotonicLinkEngine:
    """Core simulation engine for photonic link analysis."""

    def __init__(self):
        self.laser = LaserParameters()
        self.modulator = ModulatorParameters()
        self.fiber = FiberParameters()
        self.detector = PhotodetectorParameters()
        self.rf = RFParameters()
        self.system = SystemParameters()
        self.results = SimulationResults()

        # Physical constants
        self.q = constants.e                    # Electron charge
        self.h = constants.h                    # Planck's constant
        self.c = constants.c                    # Speed of light
        self.k = constants.k                    # Boltzmann constant

    def dBm_to_W(self, dBm: float) -> float:
        """Convert dBm to Watts."""
        return 1e-3 * 10**(dBm / 10.0)

    def W_to_dBm(self, W: float) -> float:
        """Convert Watts to dBm."""
        if W <= 0:
            return -200.0
        return 10.0 * np.log10(W / 1e-3)

    def dB_to_linear(self, dB: float) -> float:
        """Convert dB to linear scale."""
        return 10**(dB / 10.0)

    def linear_to_dB(self, lin: float) -> float:
        """Convert linear to dB."""
        if lin <= 0:
            return -200.0
        return 10.0 * np.log10(lin)

    def calculate_total_optical_loss(self) -> float:
        """Calculate total optical loss in dB."""
        fiber_loss = self.fiber.attenuation_dBkm * self.fiber.length_km
        connector_loss = self.system.connector_loss_dB * self.system.num_connectors
        splice_loss = self.system.splice_loss_dB * self.system.num_splices
        mod_loss = self.modulator.insertion_loss_dB if self.modulator.mod_type == "MZM" else 0.0

        total_loss = fiber_loss + connector_loss + splice_loss + mod_loss

        # Subtract EDFA gain if present
        edfa_gain = self.system.edfa_gain_dB * self.system.num_amplifiers
        net_loss = total_loss - edfa_gain

        return net_loss

    def calculate_received_optical_power(self) -> float:
        """Calculate received optical power in Watts."""
        P_laser_W = self.laser.power_mW * 1e-3
        total_loss_dB = self.calculate_total_optical_loss()
        P_received_W = P_laser_W * self.dB_to_linear(-total_loss_dB)
        return P_received_W

    def calculate_photocurrent(self, P_opt_W: float) -> float:
        """Calculate average photocurrent."""
        return self.detector.responsivity_AW * P_opt_W

    def calculate_mzm_transfer(self, V_rf: float) -> float:
        """Calculate MZM transfer function output optical power."""
        P_in = self.laser.power_mW * 1e-3
        IL = self.dB_to_linear(-self.modulator.insertion_loss_dB)
        phi_bias = np.pi * self.modulator.bias_point
        phi_rf = np.pi * V_rf / self.modulator.vpi_V

        # MZM transfer: P_out = (P_in * IL / 2) * (1 + cos(phi_bias + phi_rf))
        P_out = (P_in * IL / 2.0) * (1.0 + np.cos(phi_bias + phi_rf))
        return P_out

    def calculate_link_gain(self) -> float:
        """Calculate RF link gain in dB."""
        R_in = self.rf.impedance_ohm
        R_out = self.detector.load_resistance_ohm
        P_opt = self.calculate_received_optical_power()
        I_dc = self.calculate_photocurrent(P_opt)

        if self.modulator.mod_type == "MZM":
            # External modulation link gain
            s_rf = (np.pi * self.detector.responsivity_AW / self.modulator.vpi_V)
            total_loss_linear = self.dB_to_linear(-self.calculate_total_optical_loss())
            P_laser_W = self.laser.power_mW * 1e-3
            IL = self.dB_to_linear(-self.modulator.insertion_loss_dB)

            # Small-signal gain for MZM at quadrature
            g_link = (np.pi * self.detector.responsivity_AW * P_laser_W * IL *
                      total_loss_linear / self.modulator.vpi_V)**2
            g_link *= (R_out / R_in) * (np.sin(np.pi * self.modulator.bias_point))**2
        else:
            # Direct modulation link gain
            s_l = self.laser.slope_efficiency_WA
            total_loss_linear = self.dB_to_linear(-self.calculate_total_optical_loss())
            g_link = (s_l * self.detector.responsivity_AW * total_loss_linear)**2
            g_link *= (R_out / R_in)

        return self.linear_to_dB(g_link)

    def calculate_noise_powers(self) -> Dict[str, float]:
        """Calculate all noise power spectral densities in W/Hz."""
        P_opt = self.calculate_received_optical_power()
        I_dc = self.calculate_photocurrent(P_opt)
        R_L = self.detector.load_resistance_ohm
        T = self.detector.temperature_K

        # RIN noise PSD (W/Hz)
        rin_linear = self.dB_to_linear(self.laser.rin_dBHz)  # 1/Hz
        rin_noise = rin_linear * I_dc**2 * R_L

        # Shot noise PSD (W/Hz)
        I_dark = self.detector.dark_current_nA * 1e-9
        shot_noise = 2 * self.q * (I_dc + I_dark) * R_L

        # Thermal noise PSD (W/Hz)
        thermal_noise = 4 * self.k * T

        # ASE noise from EDFAs
        ase_noise = 0.0
        if self.system.num_amplifiers > 0:
            nf_linear = self.dB_to_linear(self.system.edfa_nf_dB)
            gain_linear = self.dB_to_linear(self.system.edfa_gain_dB)
            freq = self.c / (self.laser.wavelength_nm * 1e-9)
            ase_psd = self.system.num_amplifiers * nf_linear * gain_linear * self.h * freq
            # ASE-signal beat noise
            ase_noise = 4 * self.detector.responsivity_AW**2 * P_opt * ase_psd * R_L

        total_noise = rin_noise + shot_noise + thermal_noise + ase_noise

        return {
            'rin': rin_noise,
            'shot': shot_noise,
            'thermal': thermal_noise,
            'ase': ase_noise,
            'total': total_noise
        }

    def calculate_noise_figure(self) -> float:
        """Calculate link noise figure in dB."""
        noise = self.calculate_noise_powers()
        g_link = self.dB_to_linear(self.calculate_link_gain())
        T = self.detector.temperature_K

        # Input thermal noise PSD
        kT = self.k * T

        if g_link <= 0:
            return 100.0

        # NF = N_out / (G * N_in) = N_out / (G * kT)
        nf = noise['total'] / (g_link * kT)

        if nf <= 0:
            return 0.0

        return self.linear_to_dB(nf)

    def calculate_imd(self) -> Dict[str, float]:
        """Calculate intermodulation distortion products."""
        P_opt = self.calculate_received_optical_power()
        I_dc = self.calculate_photocurrent(P_opt)
        R_L = self.detector.load_resistance_ohm
        R_in = self.rf.impedance_ohm
        P_rf_in = self.dBm_to_W(self.rf.input_power_dBm)
        V_rf = np.sqrt(2 * P_rf_in * R_in)

        if self.modulator.mod_type == "MZM":
            phi_bias = np.pi * self.modulator.bias_point
            m = np.pi * V_rf / (2 * self.modulator.vpi_V)  # Modulation depth

            # Fundamental
            P_fund = 0.5 * (I_dc * np.sin(phi_bias) * 2 * m)**2 * R_L / 2

            # IMD2 (for non-quadrature bias)
            P_imd2 = 0.5 * (I_dc * np.cos(phi_bias) * m**2)**2 * R_L / 2

            # IMD3
            P_imd3 = 0.5 * (I_dc * np.sin(phi_bias) * m**3 / 2)**2 * R_L / 2
        else:
            # Direct modulation
            s_l = self.laser.slope_efficiency_WA
            total_loss_linear = self.dB_to_linear(-self.calculate_total_optical_loss())
            I_mod = V_rf / R_in
            P_fund = 0.5 * (s_l * self.detector.responsivity_AW *
                           total_loss_linear * I_mod)**2 * R_L
            P_imd2 = P_fund * 1e-4  # Simplified
            P_imd3 = P_fund * 1e-6  # Simplified

        return {
            'fundamental_W': max(P_fund, 1e-30),
            'imd2_W': max(P_imd2, 1e-30),
            'imd3_W': max(P_imd3, 1e-30)
        }

    def calculate_sfdr(self) -> Tuple[float, float]:
        """Calculate SFDR for 2nd and 3rd order."""
        noise = self.calculate_noise_powers()
        N_total = noise['total']  # W/Hz

        if self.modulator.mod_type == "MZM":
            P_opt = self.calculate_received_optical_power()
            I_dc = self.calculate_photocurrent(P_opt)
            R_L = self.detector.load_resistance_ohm
            R_in = self.rf.impedance_ohm
            phi_bias = np.pi * self.modulator.bias_point

            # OIP2 and OIP3 for MZM
            oip3_W = (4 / 3) * (I_dc * np.sin(phi_bias))**2 * R_L * \
                     (self.modulator.vpi_V / np.pi)**2 / (2 * R_in)

            oip2_W = 2 * (I_dc * np.sin(phi_bias))**2 * R_L * \
                     (self.modulator.vpi_V / np.pi) / (np.sqrt(2 * R_in) *
                     abs(np.cos(phi_bias)) + 1e-30)

            # SFDR = (OIP / N)^(2/3) for 3rd order, (OIP/N)^(1/2) for 2nd order
            if oip3_W > 0 and N_total > 0:
                sfdr_3 = (2.0 / 3.0) * (self.linear_to_dB(oip3_W) - self.linear_to_dB(N_total))
            else:
                sfdr_3 = 0.0

            if oip2_W > 0 and N_total > 0:
                sfdr_2 = (1.0 / 2.0) * (self.linear_to_dB(oip2_W) - self.linear_to_dB(N_total))
            else:
                sfdr_2 = 0.0
        else:
            # Simplified for direct modulation
            sfdr_3 = 110.0  # Typical value placeholder
            sfdr_2 = 90.0

        return sfdr_2, sfdr_3

    def calculate_frequency_response(self) -> Tuple[np.ndarray, np.ndarray]:
        """Calculate link frequency response."""
        freqs = np.linspace(self.rf.freq_start_GHz, self.rf.freq_stop_GHz,
                           self.rf.num_freq_points)

        # Modulator response (1st order rolloff)
        f_mod = self.modulator.bandwidth_GHz
        H_mod = 1.0 / np.sqrt(1.0 + (freqs / f_mod)**2)

        # Detector response (1st order rolloff)
        f_det = self.detector.bandwidth_GHz
        H_det = 1.0 / np.sqrt(1.0 + (freqs / f_det)**2)

        # Chromatic dispersion penalty
        wavelength_m = self.laser.wavelength_nm * 1e-9
        D = self.fiber.dispersion_ps_nm_km * 1e-6  # s/m/m -> convert properly
        L = self.fiber.length_km * 1e3  # meters
        # Dispersion-induced power fading
        beta2 = -D * wavelength_m**2 / (2 * np.pi * self.c)
        phi_disp = np.pi * beta2 * L * (freqs * 1e9)**2
        H_disp = np.cos(phi_disp)

        # Combined response
        H_total = H_mod * H_det * np.abs(H_disp)

        # Convert to dB relative to DC gain
        H_total_dB = 20.0 * np.log10(np.maximum(H_total, 1e-10))

        # Add link gain offset
        link_gain = self.calculate_link_gain()
        H_total_dB += link_gain

        return freqs, H_total_dB

    def calculate_noise_spectrum(self) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
        """Calculate noise power spectral density vs frequency."""
        freqs = np.linspace(self.rf.freq_start_GHz, self.rf.freq_stop_GHz,
                           self.rf.num_freq_points)

        P_opt = self.calculate_received_optical_power()
        I_dc = self.calculate_photocurrent(P_opt)
        R_L = self.detector.load_resistance_ohm
        T = self.detector.temperature_K

        # Frequency-dependent RIN (can model relaxation oscillation for direct mod)
        rin_linear = self.dB_to_linear(self.laser.rin_dBHz)

        if self.modulator.mod_type == "Direct":
            # Model relaxation oscillation peak
            f_r = 5.0  # GHz, typical relaxation oscillation frequency
            gamma = 2.0  # GHz, damping
            rin_freq = rin_linear * (1 + 5 * (freqs * gamma)**2 /
                       ((freqs**2 - f_r**2)**2 + (freqs * gamma)**2))
        else:
            rin_freq = rin_linear * np.ones_like(freqs)

        rin_noise = rin_freq * I_dc**2 * R_L
        shot_noise = 2 * self.q * I_dc * R_L * np.ones_like(freqs)
        thermal_noise = 4 * self.k * T * np.ones_like(freqs)

        total_noise = rin_noise + shot_noise + thermal_noise

        # Convert to dBm/Hz
        spectra = {
            'rin': self.W_to_dBm(rin_noise),
            'shot': self.W_to_dBm(shot_noise),
            'thermal': self.W_to_dBm(thermal_noise),
            'total': self.W_to_dBm(total_noise)
        }

        return freqs, spectra

    def calculate_sfdr_plot_data(self) -> Dict[str, np.ndarray]:
        """Generate data for SFDR visualization plot."""
        P_in_dBm = np.linspace(-40, 20, 200)
        noise = self.calculate_noise_powers()
        N_total = noise['total']
        bw = self.rf.bandwidth_MHz * 1e6

        P_opt = self.calculate_received_optical_power()
        I_dc = self.calculate_photocurrent(P_opt)
        R_L = self.detector.load_resistance_ohm
        R_in = self.rf.impedance_ohm

        fund_out = np.zeros_like(P_in_dBm)
        imd2_out = np.zeros_like(P_in_dBm)
        imd3_out = np.zeros_like(P_in_dBm)

        for i, p_in in enumerate(P_in_dBm):
            P_rf = self.dBm_to_W(p_in)
            V_rf = np.sqrt(2 * P_rf * R_in)

            if self.modulator.mod_type == "MZM":
                phi_bias = np.pi * self.modulator.bias_point
                m = np.pi * V_rf / (2 * self.modulator.vpi_V)

                P_f = 0.5 * (I_dc * np.sin(phi_bias) * 2 * m)**2 * R_L / 2
                P_2 = 0.5 * (I_dc * np.cos(phi_bias) * m**2)**2 * R_L / 2
                P_3 = 0.5 * (I_dc * np.sin(phi_bias) * m**3 / 2)**2 * R_L / 2
            else:
                s_l = self.laser.slope_efficiency_WA
                tl = self.dB_to_linear(-self.calculate_total_optical_loss())
                I_mod = V_rf / R_in
                P_f = 0.5 * (s_l * self.detector.responsivity_AW * tl * I_mod)**2 * R_L
                P_2 = P_f * (I_mod / 0.1)**2 * 1e-4
                P_3 = P_f * (I_mod / 0.1)**4 * 1e-6

            fund_out[i] = self.W_to_dBm(max(P_f, 1e-30))
            imd2_out[i] = self.W_to_dBm(max(P_2, 1e-30))
            imd3_out[i] = self.W_to_dBm(max(P_3, 1e-30))

        noise_floor = self.W_to_dBm(N_total * bw) * np.ones_like(P_in_dBm)

        return {
            'input_power': P_in_dBm,
            'fundamental': fund_out,
            'imd2': imd2_out,
            'imd3': imd3_out,
            'noise_floor': noise_floor
        }

    def calculate_time_domain(self) -> Dict[str, np.ndarray]:
        """Calculate time-domain waveforms."""
        f_rf = self.rf.frequency_GHz * 1e9
        num_cycles = 5
        num_points = 1000
        T_total = num_cycles / f_rf
        t = np.linspace(0, T_total, num_points)

        P_rf = self.dBm_to_W(self.rf.input_power_dBm)
        R_in = self.rf.impedance_ohm
        V_rf_peak = np.sqrt(2 * P_rf * R_in)

        # Input RF signal
        v_in = V_rf_peak * np.sin(2 * np.pi * f_rf * t)

        # Optical power waveform
        P_laser = self.laser.power_mW * 1e-3
        total_loss = self.dB_to_linear(-self.calculate_total_optical_loss())

        if self.modulator.mod_type == "MZM":
            IL = self.dB_to_linear(-self.modulator.insertion_loss_dB)
            phi_bias = np.pi * self.modulator.bias_point
            phi_rf = np.pi * v_in / self.modulator.vpi_V
            P_opt = (P_laser * IL / 2.0) * (1.0 + np.cos(phi_bias + phi_rf))
            P_opt_received = P_opt * total_loss / IL  # Don't double-count IL
        else:
            I_bias = self.laser.bias_current_mA * 1e-3
            I_th = self.laser.threshold_current_mA * 1e-3
            I_mod = v_in / R_in
            P_opt = self.laser.slope_efficiency_WA * np.maximum((I_bias + I_mod - I_th), 0)
            P_opt_received = P_opt * total_loss

        # Output photocurrent and voltage
        I_photo = self.detector.responsivity_AW * P_opt_received
        V_out = I_photo * self.detector.load_resistance_ohm

        return {
            'time_ns': t * 1e9,
            'input_V': v_in,
            'optical_power_mW': P_opt_received * 1e3,
            'output_V': V_out
        }

    def run_full_simulation(self) -> SimulationResults:
        """Run complete simulation and populate results."""
        results = SimulationResults()

        # Scalar calculations
        results.total_optical_loss_dB = self.calculate_total_optical_loss()
        P_opt = self.calculate_received_optical_power()
        results.received_optical_power_dBm = self.W_to_dBm(P_opt)
        results.photocurrent_mA = self.calculate_photocurrent(P_opt) * 1e3
        results.link_gain_dB = self.calculate_link_gain()
        results.noise_figure_dB = self.calculate_noise_figure()

        # Noise
        noise = self.calculate_noise_powers()
        results.rin_noise_dBmHz = self.W_to_dBm(noise['rin'])
        results.shot_noise_dBmHz = self.W_to_dBm(noise['shot'])
        results.thermal_noise_dBmHz = self.W_to_dBm(noise['thermal'])
        results.total_noise_dBmHz = self.W_to_dBm(noise['total'])

        # IMD
        imd = self.calculate_imd()
        bw = self.rf.bandwidth_MHz * 1e6
        results.output_rf_power_dBm = self.W_to_dBm(imd['fundamental_W'])
        results.cdr_2_dB = self.linear_to_dB(imd['fundamental_W'] / imd['imd2_W'])
        results.cdr_3_dB = self.linear_to_dB(imd['fundamental_W'] / imd['imd3_W'])

        # SNR
        signal_power = imd['fundamental_W']
        noise_power = noise['total'] * bw
        results.snr_dB = self.linear_to_dB(signal_power / noise_power) if noise_power > 0 else 0

        # SFDR
        results.sfdr_2_dBHz23, results.sfdr_3_dBHz23 = self.calculate_sfdr()

        # Frequency response
        results.frequencies_GHz, results.freq_response_dB = self.calculate_frequency_response()

        # Noise spectrum
        _, noise_spectra = self.calculate_noise_spectrum()
        results.rin_noise_spectrum = noise_spectra['rin']
        results.shot_noise_spectrum = noise_spectra['shot']
        results.thermal_noise_spectrum = noise_spectra['thermal']
        results.total_noise_spectrum = noise_spectra['total']

        # SFDR plot data
        sfdr_data = self.calculate_sfdr_plot_data()
        results.input_power_sweep_dBm = sfdr_data['input_power']
        results.fundamental_output_dBm = sfdr_data['fundamental']
        results.imd2_output_dBm = sfdr_data['imd2']
        results.imd3_output_dBm = sfdr_data['imd3']
        results.noise_floor_dBm = sfdr_data['noise_floor']

        # Time domain
        td = self.calculate_time_domain()
        results.time_ns = td['time_ns']
        results.input_signal = td['input_V']
        results.output_signal = td['output_V']
        results.optical_power_waveform = td['optical_power_mW']

        self.results = results
        return results
