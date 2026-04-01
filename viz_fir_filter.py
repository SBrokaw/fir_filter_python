import os
import argparse

import matplotlib.pyplot as plt
import numpy as np


def is_headless_environment():
    """Return True when plots should be saved instead of shown."""
    backend = (plt.get_backend() or "").lower()
    non_interactive_backend = backend in {
        "agg", "cairo", "pdf", "pgf", "ps", "svg", "template"
    } or backend.endswith("agg")
    no_display = (
        os.environ.get("DISPLAY") is None
        and os.environ.get("WAYLAND_DISPLAY") is None
    )
    return non_interactive_backend or no_display


def format_sample_rate(sample_rate):
    """Format sample rate into a stable file-name-friendly string."""
    if float(sample_rate).is_integer():
        return str(int(sample_rate))
    return f"{sample_rate:.6f}".rstrip("0").rstrip(".")


def build_output_path(source_file, sample_rate):
    """Build output image path containing source .flt file stem."""
    source_stem = os.path.splitext(os.path.basename(source_file))[0]
    source_stem = source_stem.replace(" ", "_")
    rate_str = format_sample_rate(sample_rate)
    return f"{source_stem}_{rate_str}Sps.png"


def parse_flt_file(file_path):
    """
    Parses a .flt file to extract sample rates and their corresponding coefficients.
    Returns a dictionary where keys are sample rates and values are coefficient lists.
    """
    filters = {}
    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            if ";" in line:
                sample_rate, coeffs = line.split(";")
                sample_rate = float(sample_rate.strip())
                coefficients = [float(c.strip()) for c in coeffs.split(",") if c.strip()]
                filters[sample_rate] = coefficients
    return filters


def plot_fir_filter(coefficients, sample_rate, source_file):
    """Plot the impulse and frequency response of an FIR filter."""
    headless = is_headless_environment()

    # Impulse response
    fig, (ax_impulse, ax_freq) = plt.subplots(2, 1, figsize=(12, 6))
    ax_impulse.stem(coefficients)
    ax_impulse.set_title(f"Impulse Response (Sample Rate: {sample_rate} Hz)")
    ax_impulse.set_xlabel("Sample Index")
    ax_impulse.set_ylabel("Amplitude")
    ax_impulse.grid()

    # Frequency response
    w, h = np.fft.rfftfreq(len(coefficients)), np.abs(np.fft.rfft(coefficients))
    h_db = 20 * np.log10(np.maximum(h, np.finfo(float).eps))
    ax_freq.semilogx(w * sample_rate, h_db)
    ax_freq.set_title("Frequency Response")
    ax_freq.set_xlabel("Frequency (Hz)")
    ax_freq.set_ylabel("Magnitude (dB)")
    ax_freq.grid()

    fig.tight_layout()
    if headless:
        output_path = build_output_path(source_file, sample_rate)
        fig.savefig(output_path, dpi=200)
        print(f"Saved plot to: {output_path}")
    else:
        plt.show()
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Visualize FIR filter coefficients from a .flt file."
    )
    parser.add_argument(
        "flt_file",
        type=str,
        help="Path to the .flt file containing FIR filter coefficients.",
    )
    args = parser.parse_args()

    # Parse the .flt file
    filters = parse_flt_file(args.flt_file)

    # Plot each filter
    for sample_rate, coefficients in filters.items():
        print(f"Plotting FIR filter for sample rate: {sample_rate} Hz")
        plot_fir_filter(coefficients, sample_rate, args.flt_file)
