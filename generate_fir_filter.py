import numpy as np
import scipy.signal as signal
import argparse
import os
from tm_devices import DeviceManager
from tm_devices.drivers import MSO5B
from tm_devices.helpers import PYVISA_PY_BACKEND
import tm_data_types

def generate_fir_filter(corner_freq, sample_rates, num_taps=10001, window='hamming'):
    """Generates FIR filter coefficients for different sample rates."""
    filters = {}
    for fs in sample_rates:
        nyquist = fs / 2.0
        if corner_freq >= nyquist:
            raise ValueError(f"Corner frequency {corner_freq} Hz must be less than Nyquist frequency {nyquist} Hz for sample rate {fs} Hz.")
        normalized_cutoff = corner_freq / nyquist
        if(window == 'kaiser'):
            beta = 8 if num_taps > 8 else 0.0
            coefficients = signal.firwin(num_taps, normalized_cutoff, window=('kaiser', beta))
        else:
            coefficients = signal.firwin(num_taps, normalized_cutoff, window=window)
        filters[fs] = coefficients
    return filters

def save_fir_file(filters, corner_freq, base_filename="filter"):
    """Saves FIR filter coefficients to a .flt file."""
    # check /filters/ folder exists, creates it if not
    filters_dir = "filters"
    if not os.path.exists(filters_dir):
        os.makedirs(filters_dir)

    min_fs = min(filters.keys())
    max_fs = max(filters.keys())
    filename = f"{filters_dir}/{base_filename}_{corner_freq:.3f}Hz_{min_fs/1e6:.0f}MS-{max_fs/1e9:.3f}GS.flt"
    with open(filename, 'w') as f:
        f.write("# Time response\n")
        f.write("# Based on Iconnect file\n")
        f.write(f"# Sampling clock = {max_fs / 1e9:.3f} GHz\n")
        for fs, coeffs in filters.items():
            f.write(f"{fs:.3e}; ")
            coeffs_str = ', '.join(f"{coeff:.5e}" for coeff in coeffs)
            f.write(f"{coeffs_str}\n")
    print(f"Saved: {filename}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate FIR filter files for an oscilloscope.")
    parser.add_argument("corner_freq", type=float, help="Corner frequency of the FIR filter in Hz.")
    parser.add_argument("--sample_rates", type=float, nargs='+', default=[625e6, 1.25e9, 1.5625e9, 3.125e9], 
                        help="List of sample rates in Hz (default: 625 MSps, 1.25 GSps, 1.5625 GSps, 3.125 GSps).")
    parser.add_argument("--num_taps", type=int, default=10001, help="Number of filter taps (default: 10001).")
    parser.add_argument("--window", type=str, default='kaiser', help="Window function (default: kaiser).")
    parser.add_argument("--scope_ip", type=str, default='', help="IP Address of oscilloscope for automatic filter file transfer. (default: '').")
    parser.add_argument("--base_filename", type=str, default="filter", help="Base filename for the output FIR files (default: filter).")
    args = parser.parse_args()
    
    filters = generate_fir_filter(args.corner_freq, args.sample_rates, args.num_taps, args.window)
    save_fir_file(filters, args.corner_freq, args.base_filename)
    if( args.scope_ip):
        with DeviceManager() as dm:
            dm.visa_library = PYVISA_PY_BACKEND
            oscilloscope : MSO5B = dm.add_scope(args.scope_ip)

            print(oscilloscope)
        
    print("FIR filter generation complete.")
