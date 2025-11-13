import numpy as np
import argparse
import matplotlib.pyplot as plt


def parse_flt_file(file_path):
    """
    Parses a .flt file to extract sample rates and their corresponding coefficients.
    Returns a dictionary where keys are sample rates and values are coefficient lists.
    """
    filters = {}
    with open(file_path, 'r') as file:
        for line in file:
            if ';' in line:
                sample_rate, coeffs = line.split(';')
                sample_rate = float(sample_rate.strip())
                coefficients = [float(c.strip()) for c in coeffs.split(',') if c.strip()]
                filters[sample_rate] = coefficients
    return filters


def plot_fir_filter(coefficients, sample_rate):
    """Plots the impulse and frequency response of an FIR filter."""
    # Impulse response
    plt.figure(figsize=(12, 6))
    plt.subplot(2, 1, 1)
    plt.stem(coefficients)
    plt.title(f"Impulse Response (Sample Rate: {sample_rate} Hz)")
    plt.xlabel("Sample Index")
    plt.ylabel("Amplitude")
    plt.grid()

    # Frequency response
    w, h = np.fft.rfftfreq(len(coefficients)), np.abs(np.fft.rfft(coefficients))
    plt.subplot(2, 1, 2)
    plt.semilogx(w * sample_rate, 20 * np.log10(h))
    plt.title("Frequency Response")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Magnitude (dB)")
    plt.grid()

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Visualize FIR filter coefficients from a .flt file.")
    parser.add_argument("flt_file", type=str, help="Path to the .flt file containing FIR filter coefficients.")
    args = parser.parse_args()

    # Parse the .flt file
    filters = parse_flt_file(args.flt_file)

    # Plot each filter
    for sample_rate, coefficients in filters.items():
        print(f"Plotting FIR filter for sample rate: {sample_rate} Hz")
        plot_fir_filter(coefficients, sample_rate)
