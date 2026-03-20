"""
Example usage of the Photonic Link Simulator library.

This script demonstrates how to use the simulator programmatically
without the GUI for batch simulations or integration with other tools.
"""

from src.photon_link_sim import PhotonicLinkEngine
import json


def example_1_basic_simulation():
    """Basic simulation with default parameters."""
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic C-Band RoF Link Simulation")
    print("="*70)

    engine = PhotonicLinkEngine()
    results = engine.run_full_simulation()

    print(f"Link Gain:          {results.link_gain_dB:>10.2f} dB")
    print(f"Noise Figure:       {results.noise_figure_dB:>10.2f} dB")
    print(f"SNR:                {results.snr_dB:>10.2f} dB")
    print(f"SFDR (3rd order):   {results.sfdr_3_dBHz23:>10.2f} dB·Hz^(2/3)")
    print(f"Output RF Power:    {results.output_rf_power_dBm:>10.2f} dBm")


def example_2_custom_parameters():
    """Simulation with custom laser and fiber parameters."""
    print("\n" + "="*70)
    print("EXAMPLE 2: Custom Long-Haul Fiber Link")
    print("="*70)

    engine = PhotonicLinkEngine()

    # High-power laser for long-haul
    engine.laser.power_mW = 30.0
    engine.laser.rin_dBHz = -150.0

    # Long fiber with EDFAs
    engine.fiber.length_km = 200.0
    engine.system.num_amplifiers = 3
    engine.system.edfa_gain_dB = 20.0

    # Low-noise detector
    engine.detector.responsivity_AW = 0.95
    engine.detector.dark_current_nA = 2.0

    results = engine.run_full_simulation()

    print(f"Link Configuration:")
    print(f"  - Laser Power:      {engine.laser.power_mW:.1f} mW")
    print(f"  - Fiber Length:     {engine.fiber.length_km:.0f} km")
    print(f"  - EDFAs:            {engine.system.num_amplifiers} × {engine.system.edfa_gain_dB:.0f} dB")
    print()
    print(f"Performance Metrics:")
    print(f"  - Total Loss:       {results.total_optical_loss_dB:>10.2f} dB")
    print(f"  - Rx Power:         {results.received_optical_power_dBm:>10.2f} dBm")
    print(f"  - Link Gain:        {results.link_gain_dB:>10.2f} dB")
    print(f"  - Noise Figure:     {results.noise_figure_dB:>10.2f} dB")
    print(f"  - SNR:              {results.snr_dB:>10.2f} dB")


def example_3_mzm_vs_direct():
    """Compare MZM and direct modulation performance."""
    print("\n" + "="*70)
    print("EXAMPLE 3: MZM vs Direct Modulation Comparison")
    print("="*70)

    configs = [
        ("MZM (Quadrature)", "MZM", 0.5),
        ("MZM (Null Point)", "MZM", 0.25),
        ("Direct Modulation", "Direct", 0.0),
    ]

    for name, mod_type, bias in configs:
        engine = PhotonicLinkEngine()
        engine.modulator.mod_type = mod_type
        if mod_type == "MZM":
            engine.modulator.bias_point = bias

        results = engine.run_full_simulation()

        print(f"\n{name}:")
        print(f"  Link Gain:      {results.link_gain_dB:>10.2f} dB")
        print(f"  Noise Figure:   {results.noise_figure_dB:>10.2f} dB")
        print(f"  SFDR (3rd):     {results.sfdr_3_dBHz23:>10.2f} dB·Hz^(2/3)")


def example_4_parameter_sweep():
    """Sweep fiber length and analyze impact on performance."""
    print("\n" + "="*70)
    print("EXAMPLE 4: Fiber Length Sensitivity Analysis")
    print("="*70)

    lengths = [10, 50, 100, 200]

    print(f"\n{'Length (km)':>12} {'Gain (dB)':>12} {'NF (dB)':>12} {'SNR (dB)':>12}")
    print("-" * 50)

    for length in lengths:
        engine = PhotonicLinkEngine()
        engine.fiber.length_km = length
        engine.system.num_amplifiers = max(1, length // 80)

        results = engine.run_full_simulation()
        print(f"{length:>12.0f} {results.link_gain_dB:>12.2f} "
              f"{results.noise_figure_dB:>12.2f} {results.snr_dB:>12.2f}")


def example_5_save_configuration():
    """Save and load simulation configuration."""
    print("\n" + "="*70)
    print("EXAMPLE 5: Configuration Management")
    print("="*70)

    engine = PhotonicLinkEngine()

    # Create custom configuration
    engine.laser.power_mW = 25.0
    engine.laser.wavelength_nm = 1310.0
    engine.fiber.length_km = 80.0
    engine.modulator.mod_type = "MZM"
    engine.detector.responsivity_AW = 0.92

    # Extract parameters as dict
    config = {
        'laser_power': engine.laser.power_mW,
        'laser_wavelength': engine.laser.wavelength_nm,
        'fiber_length': engine.fiber.length_km,
        'modulator_type': engine.modulator.mod_type,
        'detector_responsivity': engine.detector.responsivity_AW,
    }

    # Save to JSON
    config_file = 'example_config.json'
    with open(config_file, 'w') as f:
        json.dump(config, f, indent=2)

    print(f"Configuration saved to {config_file}")
    print(json.dumps(config, indent=2))

    # Simulate and display results
    results = engine.run_full_simulation()
    print(f"\nSimulation Results:")
    print(f"  Link Gain: {results.link_gain_dB:.2f} dB")
    print(f"  SNR: {results.snr_dB:.2f} dB")


def example_6_frequency_response():
    """Analyze frequency response characteristics."""
    print("\n" + "="*70)
    print("EXAMPLE 6: Frequency Response Analysis")
    print("="*70)

    engine = PhotonicLinkEngine()
    engine.rf.freq_start_GHz = 0.1
    engine.rf.freq_stop_GHz = 40.0
    engine.rf.num_freq_points = 100

    results = engine.run_full_simulation()

    # Find -3dB bandwidth
    max_gain = max(results.freq_response_dB)
    cutoff_gain = max_gain - 3

    # Find frequencies near -3dB point
    idx_3db = min(range(len(results.freq_response_dB)),
                  key=lambda i: abs(results.freq_response_dB[i] - cutoff_gain))

    print(f"\nFrequency Response Characteristics:")
    print(f"  DC Gain:           {results.freq_response_dB[0]:>10.2f} dB")
    print(f"  Max Gain:          {max_gain:>10.2f} dB")
    print(f"  -3dB Frequency:    {results.frequencies_GHz[idx_3db]:>10.2f} GHz")
    print(f"  Modulator BW:      {engine.modulator.bandwidth_GHz:>10.2f} GHz")
    print(f"  Detector BW:       {engine.detector.bandwidth_GHz:>10.2f} GHz")


def example_7_noise_analysis():
    """Detailed noise breakdown analysis."""
    print("\n" + "="*70)
    print("EXAMPLE 7: Noise Component Analysis")
    print("="*70)

    engine = PhotonicLinkEngine()
    results = engine.run_full_simulation()

    print(f"\nNoise Power Spectral Densities:")
    print(f"  RIN Noise:         {results.rin_noise_dBmHz:>10.2f} dBm/Hz")
    print(f"  Shot Noise:        {results.shot_noise_dBmHz:>10.2f} dBm/Hz")
    print(f"  Thermal Noise:     {results.thermal_noise_dBmHz:>10.2f} dBm/Hz")
    print(f"  Total Noise:       {results.total_noise_dBmHz:>10.2f} dBm/Hz")

    # Convert to linear for comparison
    from src.photon_link_sim.simulator import PhotonicLinkEngine as Engine
    eng = Engine()

    rin_linear = eng.dBm_to_W(results.rin_noise_dBmHz)
    shot_linear = eng.dBm_to_W(results.shot_noise_dBmHz)
    thermal_linear = eng.dBm_to_W(results.thermal_noise_dBmHz)
    total_linear = eng.dBm_to_W(results.total_noise_dBmHz)

    print(f"\nNoise Contribution (%):")
    print(f"  RIN:               {100*rin_linear/total_linear:>10.1f}%")
    print(f"  Shot:              {100*shot_linear/total_linear:>10.1f}%")
    print(f"  Thermal:           {100*thermal_linear/total_linear:>10.1f}%")


def main():
    """Run all examples."""
    try:
        example_1_basic_simulation()
        example_2_custom_parameters()
        example_3_mzm_vs_direct()
        example_4_parameter_sweep()
        example_5_save_configuration()
        example_6_frequency_response()
        example_7_noise_analysis()

        print("\n" + "="*70)
        print("All examples completed successfully!")
        print("="*70)

    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
