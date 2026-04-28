"""
═══════════════════════════════════════════════════════════════
  DSP Engine — Digital Signal Processing for UWB Simulation
  Stealth Military Signal Communication
═══════════════════════════════════════════════════════════════
"""
import numpy as np
from scipy.fft import fft, ifft, fftfreq
from scipy.signal import fftconvolve
import matplotlib.pyplot as plt
import matplotlib
import json, os

matplotlib.rcParams['font.family'] = 'monospace'

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'signal_db.json')

# ──────────────────── TEXT ↔ BINARY ────────────────────

def text_to_ascii(text):
    """Convert text string to list of ASCII codes."""
    return [ord(c) for c in text]

def ascii_to_binary(codes):
    """Convert ASCII codes to 8-bit binary string."""
    return ''.join(format(c, '08b') for c in codes)

def binary_to_polarities(binary_str):
    """Map binary to bipolar: '1' → +1, '0' → −1."""
    return np.array([1.0 if b == '1' else -1.0 for b in binary_str])

def polarities_to_binary(polarities):
    """Map bipolar back to binary string."""
    return ''.join('1' if p >= 0 else '0' for p in polarities)

def binary_to_text(binary_str):
    """Convert binary string back to text."""
    chars = []
    for i in range(0, len(binary_str), 8):
        byte = binary_str[i:i+8]
        if len(byte) == 8:
            code = int(byte, 2)
            if 0 < code < 128:
                chars.append(chr(code))
            else:
                chars.append('?')
    return ''.join(chars)

# ──────────────────── SIGNAL GENERATION ────────────────────

def gaussian_pulse(sigma, num_samples):
    """Generate a normalized Gaussian pulse: p(t) = e^(-t²/2σ²)."""
    t = np.arange(num_samples) - num_samples / 2
    return np.exp(-t**2 / (2 * sigma**2))

def generate_signal(polarities, sigma, samples_per_bit):
    """Build the complete pulse train s(t) from polarities."""
    template = gaussian_pulse(sigma, samples_per_bit)
    total = len(polarities) * samples_per_bit
    signal = np.zeros(total)
    for i, p in enumerate(polarities):
        start = i * samples_per_bit
        signal[start:start + samples_per_bit] = p * template
    return signal

def generate_awgn(length, noise_power):
    """Generate Additive White Gaussian Noise."""
    return np.random.randn(length) * noise_power

def add_signals(signal, noise):
    """Combine signal and noise: r(t) = s(t) + n(t)."""
    return signal + noise

# ──────────────────── FOURIER ANALYSIS ────────────────────

def compute_fft(signal):
    """Compute FFT and return spectrum + frequencies."""
    N = len(signal)
    spectrum = fft(signal)
    freqs = fftfreq(N)
    magnitude = np.abs(spectrum)
    phase = np.angle(spectrum)
    return spectrum, freqs, magnitude, phase

def compute_ifft(spectrum):
    """Inverse FFT."""
    return np.real(ifft(spectrum))

# ──────────────────── MATCHED FILTER ────────────────────

def matched_filter(noisy_signal, template):
    """Cross-correlate received signal with template pulse (Convolution Theorem)."""
    return fftconvolve(noisy_signal, template[::-1], mode='same')

def extract_polarities(filtered, samples_per_bit, num_bits):
    """Integrate the matched filter output over each bit period to recover polarities.
    
    Using mode='same', peaks align with the original pulse centers.
    Integrating over each bit window is more robust than point-sampling.
    """
    polarities = []
    for i in range(num_bits):
        start = i * samples_per_bit
        end = start + samples_per_bit
        if end <= len(filtered):
            bit_energy = np.sum(filtered[start:end])
            polarities.append(1.0 if bit_energy >= 0 else -1.0)
        else:
            polarities.append(1.0)
    return np.array(polarities)

def compute_snr(signal, noise):
    """Compute Signal-to-Noise Ratio in dB."""
    sp = np.sum(signal**2)
    np_ = np.sum(noise**2)
    if np_ == 0:
        return float('inf')
    return 10 * np.log10(sp / np_)

# ──────────────────── DATABASE ────────────────────

def save_to_database(data_dict):
    """Save signal data to JSON file (simulated tactical database)."""
    save_data = {}
    for k, v in data_dict.items():
        if isinstance(v, np.ndarray):
            save_data[k] = v.tolist()
        else:
            save_data[k] = v
    with open(DB_PATH, 'w') as f:
        json.dump(save_data, f)

def load_from_database():
    """Load signal data from JSON file."""
    if not os.path.exists(DB_PATH):
        return None
    with open(DB_PATH, 'r') as f:
        data = json.load(f)
    # Convert lists back to numpy arrays
    for key in ['noisy_signal', 'clean_signal', 'noise']:
        if key in data:
            data[key] = np.array(data[key])
    return data

# ──────────────────── PLOTTING ────────────────────

COLORS = {
    'bg': '#060a09',
    'plot_bg': '#040807',
    'green': '#00ff41',
    'green_dim': '#0d7c3f',
    'amber': '#ff8c00',
    'cyan': '#00e5ff',
    'red': '#ff2d2d',
    'grid': '#0a2a1a',
    'text': '#7faa8e',
    'text_dim': '#3d6b50',
}

def _style_ax(ax, title='', xlabel='', ylabel=''):
    """Apply military terminal styling to a matplotlib axis."""
    ax.set_facecolor(COLORS['plot_bg'])
    ax.set_title(title, color=COLORS['green'], fontsize=10, fontweight='bold', loc='left', pad=8)
    ax.set_xlabel(xlabel, color=COLORS['text'], fontsize=8)
    ax.set_ylabel(ylabel, color=COLORS['text'], fontsize=8)
    ax.tick_params(colors=COLORS['text_dim'], labelsize=7)
    ax.grid(True, alpha=0.15, color=COLORS['green_dim'], linewidth=0.5)
    for spine in ax.spines.values():
        spine.set_color(COLORS['grid'])

def plot_waveform(data, color='#00ff41', title='', ylabel='Amplitude', figsize=(10, 2.5)):
    """Create a styled waveform plot."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor(COLORS['bg'])
    ax.plot(data, color=color, linewidth=0.6, alpha=0.9)
    ax.fill_between(range(len(data)), data, alpha=0.08, color=color)
    _style_ax(ax, title=title, xlabel='Time (samples)', ylabel=ylabel)
    fig.tight_layout()
    return fig

def plot_spectrum(magnitude, freqs=None, color='#00e5ff', title='', figsize=(10, 2.5)):
    """Create a styled frequency spectrum plot."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor(COLORS['bg'])
    half = len(magnitude) // 2
    x = freqs[:half] if freqs is not None else np.arange(half)
    ax.fill_between(x, magnitude[:half], alpha=0.3, color=color)
    ax.plot(x, magnitude[:half], color=color, linewidth=0.6)
    _style_ax(ax, title=title, xlabel='Frequency (ξ)', ylabel='|F(ξ)|')
    fig.tight_layout()
    return fig

def plot_comparison(data1, data2, color1='#00ff41', color2='#ff8c00',
                    label1='Signal', label2='Noise', title='', figsize=(10, 3)):
    """Overlay two waveforms for comparison."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor(COLORS['bg'])
    ax.plot(data1, color=color1, linewidth=0.7, alpha=0.85, label=label1)
    ax.plot(data2, color=color2, linewidth=0.5, alpha=0.6, label=label2)
    _style_ax(ax, title=title, ylabel='Amplitude')
    ax.legend(facecolor=COLORS['plot_bg'], edgecolor=COLORS['grid'],
              labelcolor=COLORS['text'], fontsize=8)
    fig.tight_layout()
    return fig

def plot_dual_spectrum(mag1, mag2, freqs, color1='#00ff41', color2='#ff8c00',
                       label1='|S(ξ)|', label2='|N(ξ)|', title='', figsize=(10, 3)):
    """Overlay two spectra for comparison."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor(COLORS['bg'])
    half = len(mag1) // 2
    x = freqs[:half]
    ax.fill_between(x, mag2[:half], alpha=0.2, color=color2)
    ax.plot(x, mag2[:half], color=color2, linewidth=0.5, alpha=0.7, label=label2)
    ax.plot(x, mag1[:half], color=color1, linewidth=0.8, alpha=0.9, label=label1)
    _style_ax(ax, title=title, xlabel='Frequency (ξ)', ylabel='|F(ξ)|')
    ax.legend(facecolor=COLORS['plot_bg'], edgecolor=COLORS['grid'],
              labelcolor=COLORS['text'], fontsize=8)
    fig.tight_layout()
    return fig

def plot_bit_recovery(polarities, figsize=(10, 2)):
    """Plot recovered bit polarities as a step function."""
    fig, ax = plt.subplots(figsize=figsize)
    fig.patch.set_facecolor(COLORS['bg'])
    expanded = np.repeat(polarities, 8)
    colors_arr = [COLORS['green'] if p > 0 else COLORS['red'] for p in polarities]
    for i, p in enumerate(polarities):
        c = COLORS['green'] if p > 0 else COLORS['red']
        ax.bar(i, p, color=c, alpha=0.7, width=0.8, edgecolor='none')
    ax.axhline(y=0, color=COLORS['text_dim'], linewidth=0.5)
    _style_ax(ax, title='RECOVERED BIT POLARITIES', ylabel='Polarity')
    ax.set_ylim(-1.5, 1.5)
    fig.tight_layout()
    return fig

# ──────────────────── CUSTOM CSS ────────────────────

MILITARY_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&display=swap');

.main .block-container { max-width: 900px; }

h1, h2, h3 {
    font-family: 'Orbitron', monospace !important;
    letter-spacing: 2px !important;
}

.stAlert > div {
    border-radius: 6px !important;
}

div[data-testid="stExpander"] {
    border: 1px solid rgba(0,255,65,0.15) !important;
    border-radius: 6px !important;
    background: rgba(0,0,0,0.3) !important;
}

.math-insight {
    background: rgba(0,0,0,0.3);
    border-left: 3px solid #ff8c00;
    border-radius: 0 6px 6px 0;
    padding: 1rem 1.2rem;
    margin: 1rem 0;
}

.math-insight h4 {
    color: #ff8c00 !important;
    font-family: 'Orbitron', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 2px;
    margin-bottom: 0.5rem;
}

.decoded-box {
    text-align: center;
    padding: 2rem;
    background: rgba(0,255,65,0.03);
    border: 2px solid rgba(0,255,65,0.3);
    border-radius: 8px;
    margin: 1rem 0;
}

.decoded-box h2 {
    color: #00ff41 !important;
    text-shadow: 0 0 20px rgba(0,255,65,0.4);
    letter-spacing: 4px;
    font-size: 2rem !important;
}

.status-line {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 0.6rem 1rem;
    background: rgba(0,0,0,0.3);
    border: 1px solid rgba(0,255,65,0.15);
    border-radius: 6px;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.85rem;
    color: #7faa8e;
}

.status-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    display: inline-block;
}

.status-dot.green { background: #00ff41; box-shadow: 0 0 8px rgba(0,255,65,0.6); }
.status-dot.amber { background: #ff8c00; box-shadow: 0 0 8px rgba(255,140,0,0.6); }
.status-dot.red   { background: #ff2d2d; box-shadow: 0 0 8px rgba(255,45,45,0.6); }

.data-row {
    background: rgba(0,0,0,0.4);
    border: 1px solid rgba(0,255,65,0.1);
    border-radius: 6px;
    padding: 0.7rem 1rem;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.8rem;
    overflow-x: auto;
    margin: 0.5rem 0;
    line-height: 1.8;
}

.scan-overlay {
    position: fixed; top:0; left:0; right:0; bottom:0;
    pointer-events: none; z-index: 9999;
    background: repeating-linear-gradient(
        0deg, transparent, transparent 2px,
        rgba(0,255,65,0.012) 2px, rgba(0,255,65,0.012) 4px
    );
}
</style>
<div class="scan-overlay"></div>
"""

def inject_css():
    """Inject military terminal CSS into Streamlit page."""
    import streamlit as st
    st.markdown(MILITARY_CSS, unsafe_allow_html=True)

def math_insight(title, latex_str, explanation):
    """Render a mathematical insight box."""
    import streamlit as st
    st.markdown(f"""
    <div class="math-insight">
        <h4>⬡ {title}</h4>
    </div>
    """, unsafe_allow_html=True)
    st.latex(latex_str)
    st.caption(explanation)

def status_line(text, color='green'):
    """Render a military status line."""
    import streamlit as st
    st.markdown(f"""
    <div class="status-line">
        <span class="status-dot {color}"></span>
        {text}
    </div>
    """, unsafe_allow_html=True)

def data_row(html_content):
    """Render a styled data display row."""
    import streamlit as st
    st.markdown(f'<div class="data-row">{html_content}</div>', unsafe_allow_html=True)
