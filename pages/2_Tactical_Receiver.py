"""
═══════════════════════════════════════════════════════════════
  📡 THE TACTICAL RECEIVER — Module C
  Intercept → FFT Analyze → Fourier Decode → Extract Message
═══════════════════════════════════════════════════════════════
"""
import streamlit as st
import numpy as np
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from utils.dsp import (
    inject_css, load_from_database, gaussian_pulse, compute_fft,
    matched_filter, extract_polarities, polarities_to_binary, binary_to_text,
    plot_waveform, plot_spectrum, plot_dual_spectrum, plot_bit_recovery,
    math_insight, status_line, data_row
)

st.set_page_config(page_title="📡 Tactical Receiver", page_icon="📡", layout="centered")
inject_css()

# ═══════════════════════════════════════════════════
#  HEADER
# ═══════════════════════════════════════════════════
st.markdown("## 📡 TACTICAL RECEIVER")
st.markdown("##### MODULE C — Fourier-Based Signal Intelligence & Decryption")
st.divider()

# ═══════════════════════════════════════════════════
#  SIGNAL INTERCEPTION
# ═══════════════════════════════════════════════════
st.markdown("### 🔍 SIGNAL INTERCEPTION")

if st.button("◈ INTERCEPT SIGNAL FROM DATABASE ◈", type="primary", use_container_width=True):
    data = load_from_database()
    if data is None:
        st.error("❌ No transmission found in tactical database. Return to **🔒 Stealth Sender** first.")
        st.stop()
    else:
        st.session_state['intercepted'] = True
        st.session_state['data'] = data
        status_line("Signal intercepted successfully from tactical database.", 'green')

if not st.session_state.get('intercepted'):
    st.info("👆 Click above to scan the tactical database for intercepted transmissions.")
    st.stop()

data = st.session_state['data']
noisy_signal = data['noisy_signal']
clean_signal = data['clean_signal']
noise = data['noise']
sigma = data['sigma']
spb = data['samples_per_bit']
num_bits = data['num_bits']

# ═══════════════════════════════════════════════════
#  RAW INTERCEPTED DATA
# ═══════════════════════════════════════════════════
st.divider()
st.markdown("### 📊 RAW INTERCEPTED DATA")
st.markdown('<span style="color:#7faa8e;font-size:0.8rem">To a standard scanner: random thermal noise</span>', unsafe_allow_html=True)

status_line(f"Intercepted <strong>{len(noisy_signal):,}</strong> samples  │  "
            f"σ = {sigma}  │  {spb} samples/bit  │  {num_bits} bits", 'green')

with st.expander("🗄️ RAW DATA (appears as random numbers)"):
    preview = noisy_signal[:30]
    st.code(f"[{', '.join(f'{v:.6f}' for v in preview)}, ...]\n"
            f"Length: {len(noisy_signal)} samples",
            language="text")

fig_raw = plot_waveform(noisy_signal, color='#00e5ff',
                        title='r(t) — INTERCEPTED SIGNAL (APPEARS AS RANDOM NOISE)')
st.pyplot(fig_raw)

# ═══════════════════════════════════════════════════
#  FOURIER ANALYSIS (FFT)
# ═══════════════════════════════════════════════════
st.divider()
st.markdown("### ∿ FOURIER ANALYSIS")
st.markdown('<span style="color:#ff8c00;font-size:0.8rem">Fast Fourier Transform — Searching for hidden patterns</span>', unsafe_allow_html=True)

with st.spinner("Computing FFT of intercepted signal..."):
    # FFT of noisy signal
    spectrum_r, freqs_r, mag_r, phase_r = compute_fft(noisy_signal)

    # FFT of clean and noise components (for proof)
    spectrum_s, freqs_s, mag_s, phase_s = compute_fft(clean_signal)
    spectrum_n, freqs_n, mag_n, phase_n = compute_fft(noise)

fig_spec = plot_spectrum(mag_r, freqs_r, color='#ff8c00',
                         title='|R(ξ)| — MAGNITUDE SPECTRUM OF INTERCEPTED SIGNAL')
st.pyplot(fig_spec)

status_line("Magnitude spectrum is <strong>FLAT</strong> — no discernible signal peaks. "
            "Signal is hidden within the noise floor.", 'amber')

math_insight(
    "OBSERVATION: FLAT SPECTRUM",
    r"|R(\xi)| = |S(\xi) + N(\xi)| \approx |N(\xi)| \quad \text{(signal hidden below noise floor)}",
    "The UWB Gaussian pulse has an extremely wide bandwidth. Its energy is spread so thinly "
    "across all frequencies that |R(ξ)| shows no discernible peaks — the signal is buried "
    "below the noise floor at every frequency. A standard frequency scanner sees only thermal noise."
)

# ═══════════════════════════════════════════════════
#  FOURIER TRANSFORM PROPERTIES (PROOFS)
# ═══════════════════════════════════════════════════
st.divider()
st.markdown("### ∑ FOURIER TRANSFORM PROPERTIES")
st.markdown('<span style="color:#00e5ff;font-size:0.8rem">Mathematical proofs for signal recovery</span>', unsafe_allow_html=True)

# ─── Property 1: Time-Shifting ───
with st.expander("⬡ PROPERTY 1: TIME-SHIFTING (Data hidden in phase)", expanded=True):
    st.latex(r"\mathcal{F}\{f(t - t_0)\} = \hat{f}(\xi)\,e^{-2\pi i t_0 \xi}")
    st.markdown("""
    **How data hides in phase:** When a pulse is delayed by $t_0$, its Fourier Transform
    acquires a phase factor $e^{-2\\pi i t_0 \\xi}$, but the **magnitude** $|\\hat{f}(\\xi)|$ remains unchanged.
    """)
    st.latex(r"|\\mathcal{F}\{f(t-t_0)\}| = |\hat{f}(\xi)| \quad \text{(magnitude unchanged)}")
    st.markdown("""
    This means the information (bit positions) is encoded entirely in the **phase** of
    the spectrum — invisible to any magnitude-only detector. The data is there, but
    you cannot see it by looking at the power spectrum alone.
    """)

    # Show phase spectrum
    fig_phase = plot_waveform(phase_r[:len(phase_r)//2], color='#00e5ff',
                              title='Phase Spectrum arg(R(ξ)) — DATA IS HIDDEN HERE',
                              ylabel='Phase (radians)')
    st.pyplot(fig_phase)

# ─── Property 2: Linearity ───
with st.expander("⬡ PROPERTY 2: LINEARITY (Separating signal from noise)", expanded=True):
    st.latex(r"\mathcal{F}\{s(t) + n(t)\} = S(\xi) + N(\xi)")
    st.markdown("""
    **Separating signal from noise:** Since the Fourier Transform is linear,
    the transform of the received signal $r(t) = s(t) + n(t)$ equals $S(\\xi) + N(\\xi)$.
    This additive structure allows us to design a filter that enhances $S(\\xi)$
    while suppressing $N(\\xi)$.
    """)

    # Show signal vs noise spectrum
    fig_dual = plot_dual_spectrum(mag_s, mag_n, freqs_s,
                                  color1='#00ff41', color2='#ff8c00',
                                  label1='|S(ξ)| Signal', label2='|N(ξ)| Noise',
                                  title='LINEARITY: |S(ξ)| vs |N(ξ)| — Signal Component Hidden Below Noise')
    st.pyplot(fig_dual)

    st.caption("The green signal spectrum is buried beneath the orange noise spectrum — "
               "confirming the signal is invisible in the frequency domain.")

# ─── Property 3: Convolution Theorem ───
with st.expander("⬡ PROPERTY 3: CONVOLUTION THEOREM (The extraction key)", expanded=True):
    st.latex(r"\mathcal{F}\{f * g\} = \mathcal{F}\{f\} \cdot \mathcal{F}\{g\}")
    st.markdown("""
    **The matched filter:** Cross-correlating the received signal with the known pulse
    template is equivalent to multiplication in the frequency domain:
    """)
    st.latex(r"y(t) = r(t) \star p(-t) \;\Longleftrightarrow\; Y(\xi) = R(\xi) \cdot P^*(\xi)")
    st.markdown("""
    This operation **maximizes the Signal-to-Noise Ratio** at each bit position,
    creating clear peaks where the original pulses were located. The matched filter
    is the optimal linear filter for detecting known signals in white noise (Neyman-Pearson criterion).
    """)

# ═══════════════════════════════════════════════════
#  MATCHED FILTER EXTRACTION
# ═══════════════════════════════════════════════════
st.divider()
st.markdown("### ⊛ MATCHED FILTER EXTRACTION")
st.markdown('<span style="color:#00ff41;font-size:0.8rem">Applying Convolution Theorem to recover hidden pulses</span>', unsafe_allow_html=True)

with st.spinner("Applying matched filter via Convolution Theorem..."):
    template = gaussian_pulse(sigma, spb)
    filtered = matched_filter(noisy_signal, template)
    recovered_polarities = extract_polarities(filtered, spb, num_bits)

fig_filt = plot_waveform(filtered,
                         color='#00ff41',
                         title='y(t) = r(t) ⊛ p(−t) — MATCHED FILTER OUTPUT',
                         figsize=(10, 3))
st.pyplot(fig_filt)

status_line("Clear peaks detected at bit positions — polarities recoverable.", 'green')

# Bit recovery plot
fig_bits = plot_bit_recovery(recovered_polarities)
st.pyplot(fig_bits)

# ═══════════════════════════════════════════════════
#  DECODED MESSAGE
# ═══════════════════════════════════════════════════
st.divider()
st.markdown("### 🔓 DECODED INTELLIGENCE")

recovered_binary = polarities_to_binary(recovered_polarities)
decoded_text = binary_to_text(recovered_binary)

# Binary → ASCII display
with st.expander("📋 RECOVERED BINARY → ASCII", expanded=True):
    bin_html = ""
    for i in range(0, len(recovered_binary), 8):
        byte = recovered_binary[i:i+8]
        if len(byte) == 8:
            code = int(byte, 2)
            char = chr(code) if 0 < code < 128 else '?'
            bin_html += f'<span style="color:#00ff41">{byte}</span>'
            bin_html += '<span style="color:#3d6b50"> → </span>'
            bin_html += f'<span style="color:#00e5ff">{code}</span>'
            bin_html += '<span style="color:#3d6b50"> → </span>'
            bin_html += f'<span style="color:#ff8c00;font-size:1.1em">\'{char}\'</span>'
            if i + 8 < len(recovered_binary):
                bin_html += '&nbsp;&nbsp;<span style="color:#3d6b50">│</span>&nbsp;&nbsp;'
    data_row(bin_html)

# ─── THE BIG REVEAL ───
st.markdown(f"""
<div class="decoded-box">
    <p style="color:#3d6b50;font-size:0.75rem;letter-spacing:3px;margin-bottom:0.5rem">★ DECRYPTED MESSAGE ★</p>
    <h2>{decoded_text}</h2>
</div>
""", unsafe_allow_html=True)

# ─── Complete Decoding Chain ───
math_insight(
    "COMPLETE DECODING CHAIN",
    r"\text{Noise} \xrightarrow{\text{FFT}} R(\xi) "
    r"\xrightarrow{\text{Matched Filter}} Y(\xi) = R(\xi) \cdot P^*(\xi) "
    r"\xrightarrow{\text{IFFT}} y(t) "
    r"\xrightarrow{\text{Threshold}} a_k "
    r"\xrightarrow{\text{Decode}} \text{Message}",
    "The entire recovery exploits: (1) Time-Frequency Uncertainty hides the signal as flat noise, "
    "(2) Time-Shifting Property encodes data in phase, (3) Linearity allows signal/noise separation, "
    "(4) Convolution Theorem enables optimal matched filtering for maximum SNR extraction."
)

status_line("Mission complete. Intelligence extracted successfully.", 'green')

st.divider()
st.markdown(
    '<p style="text-align:center;color:#3d6b50;font-size:0.7rem;letter-spacing:2px">'
    'CLASSIFIED • RECEIVER MODULE • AUTHORIZED PERSONNEL ONLY</p>',
    unsafe_allow_html=True
)
