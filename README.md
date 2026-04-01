# FIR Filter Generator for Oscilloscopes

A Python toolset for generating and visualizing Finite Impulse Response (FIR) low-pass filters for Tektronix oscilloscopes. This project provides utilities to create filter coefficients for multiple sample rates and visualize their frequency and impulse responses.

## Features

- **Generate FIR Filters**: Create low-pass FIR filter coefficients for multiple sample rates simultaneously
- **Multiple Window Functions**: Support for Kaiser, Hamming, and other windowing functions
- **Customizable Parameters**: Adjustable number of taps and corner frequencies
- **Visualization**: Plot impulse response and frequency response of generated filters
- **Oscilloscope Integration**: Optional automatic filter file transfer to Tektronix MSO5B oscilloscopes via IP address
- **Multiple Sample Rates**: Generate filters for 625 MSps, 1.25 GSps, 1.5625 GSps, and 3.125 GSps (or custom rates)

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd fir_filter_python
```

2. Install the required dependencies:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Requirements

- Python 3.x
- numpy
- scipy
- matplotlib
- pyvisa-py
- pyvisa
- tm_devices

## Usage

### Generating FIR Filters

Generate a FIR filter with a specific corner frequency:

```bash
python generate_fir_filter.py <corner_freq> [options]
```

**Example:**
```bash
# Generate a 5 kHz low-pass filter with default settings
python generate_fir_filter.py 5000

# Generate a 300 kHz filter with custom sample rates and Kaiser window
python generate_fir_filter.py 300000 --sample_rates 625e6 1.25e9 3.125e9 --window kaiser

# Generate a filter and upload to oscilloscope
python generate_fir_filter.py 10000 --scope_ip 192.168.1.100
```

**Command-line Arguments:**
- `corner_freq` (required): Corner frequency of the FIR filter in Hz
- `--sample_rates`: List of sample rates in Hz (default: 625 MSps, 1.25 GSps, 1.5625 GSps, 3.125 GSps)
- `--num_taps`: Number of filter taps (default: 10001)
- `--window`: Window function - 'kaiser', 'hamming', etc. (default: 'kaiser')
- `--scope_ip`: IP address of oscilloscope for automatic filter file transfer (optional)
- `--base_filename`: Base filename for output FIR files (default: 'filter')

Generated filter files are saved in the `filters/` directory with the format:
```
filter_<corner_freq>Hz_<min_sample_rate>MS-<max_sample_rate>GS.flt
```

### Visualizing FIR Filters

Visualize an existing filter file:

```bash
python viz_fir_filter.py <path_to_flt_file>
```

**Example:**
```bash
# Visualize a filter file
python viz_fir_filter.py filters/filter_5000.0Hz_625MS-3.125GS.flt
```

The visualization displays:
- **Impulse Response**: Shows the filter coefficients as a stem plot
- **Frequency Response**: Shows the magnitude response in dB vs frequency

In headless environments (for example WSL2 without an active display, or when using a non-interactive Matplotlib backend), plots are saved automatically as PNG files instead of being shown in a window.

Saved image names follow this pattern:

```
<input_flt_filename_without_extension>_<sample_rate>Sps.png
```

Example:

```
R_TFT_50mohm_filt_100001_0,272nH_0ns_1,5625GS_1562500000Sps.png
```

## Project Structure

```
fir_filter_python/
??? generate_fir_filter.py    # Main script for generating FIR filters
??? viz_fir_filter.py         # Script for visualizing filter files
??? requirements.txt          # Python dependencies
??? filters/                  # Generated filter files (.flt)
??? example_filters/          # Example filter files
??? logs/                     # Device connection logs
```

## Filter File Format

The generated `.flt` files contain:
- Header comments with metadata
- Sample rate and corresponding coefficients on each line
- Format: `<sample_rate>; <coeff1>, <coeff2>, ..., <coeffN>`

Example:
```
# Time response
# Based on Iconnect file
# Sampling clock = 3.125 GHz
6.250e+08; 1.234e-05, 2.345e-05, ...
3.125e+09; 1.234e-05, 2.345e-05, ...
```

## Notes

- Corner frequency must be less than the Nyquist frequency (half the sample rate) for each sample rate
- Default Kaiser window uses beta=8 for filters with more than 8 taps
- Generated filters are optimized for Tektronix MSO5B series oscilloscopes


## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
