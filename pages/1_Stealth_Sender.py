"""
═══════════════════════════════════════════════════════════════
  🔒 THE STEALTH SENDER — Modules A & B
  Encode → Pulse Generate → Channel Simulate → Transmit
═══════════════════════════════════════════════════════════════
"""
import streamlit as st
import numpy as np
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from utils.dsp import (
    inject_css, text_to_ascii, ascii_to_binary, binary_to_polarities,
    gaussian_pulse, generate_signal, generate_awgn, add_signals, compute_snr,
    save_to_database, plot_waveform, plot_comparison, math_insight, status_line, data_row
)

st.set_page_config(page_title="🔒 Stealth Sender", page_icon="🔒", layout="centered")
inject_css()

# ═══════════════════════════════════════════════════
#  HEADER
# ═══════════════════════════════════════════════════
st.markdown("## 🔒 TACTICAL SENDER")
st.markdown("##### MODULE A — Ultra-Wideband Pulse Transmission System")
st.divider()

# ═══════════════════════════════════════════════════
#  MODULE A: MESSAGE ENCODING
# ═══════════════════════════════════════════════════
st.markdown("### ✉ MESSAGE ENCODING")
st.markdown('<span style="color:#7faa8e;font-size:0.8rem">MODULE A — Text to Bipolar Polarity Conversion</span>', unsafe_allow_html=True)

message = st.text_input(
    "ENTER TACTICAL MESSAGE",
    max_chars=50,
    placeholder="Type your classified message here...",
    help="Maximum 50 characters. ASCII printable characters only."
)

if message:
    # ─── ASCII Conversion ───
    ascii_codes = text_to_ascii(message)
    binary_str = ascii_to_binary(ascii_codes)
    polarities = binary_to_polarities(binary_str)

    with st.expander("📋 STEP 1 — ASCII CONVERSION", expanded=True):
        ascii_html = ""
        for i, ch in enumerate(message):
            ascii_html += f'<span style="color:#ff8c00">\'{ch}\'</span>'
            ascii_html += '<span style="color:#3d6b50"> → </span>'
            ascii_html += f'<span style="color:#00e5ff">{ascii_codes[i]}</span>'
            if i < len(message) - 1:
                ascii_html += '&nbsp;&nbsp;<span style="color:#3d6b50">│</span>&nbsp;&nbsp;'
        data_row(ascii_html)

    with st.expander("📋 STEP 2 — BINARY ENCODING", expanded=True):
        bin_html = ""
        for i in range(len(ascii_codes)):
            byte = binary_str[i*8:(i+1)*8]
            bin_html += f'<span style="color:#00e5ff">{ascii_codes[i]}</span>'
            bin_html += '<span style="color:#3d6b50"> → </span>'
            bin_html += f'<span style="color:#00ff41">{byte}</span>'
            if i < len(ascii_codes) - 1:
                bin_html += '&nbsp;&nbsp;<span style="color:#3d6b50">│</span>&nbsp;&nbsp;'
        data_row(bin_html)

    with st.expander("📋 STEP 3 — POLARITY MAPPING", expanded=True):
        pol_html = ""
        for i, b in enumerate(binary_str):
            p = polarities[i]
            if p > 0:
                pol_html += '<span style="color:#00ff41;font-weight:bold">+1</span>'
            else:
                pol_html += '<span style="color:#ff2d2d;font-weight:bold">−1</span>'
            if (i + 1) % 8 == 0 and i < len(binary_str) - 1:
                pol_html += ' <span style="color:#3d6b50">│</span> '
            else:
                pol_html += ' '
        data_row(pol_html)

    math_insight(
        "ENCODING SCHEME",
        r"b_k \mapsto a_k = \begin{cases} +1 & b_k = 1 \\ -1 & b_k = 0 \end{cases}",
        "Each character → ASCII code → 8-bit binary → bipolar polarity. "
        "This bipolar NRZ encoding centers the signal at zero mean, improving detection in noise."
    )

    # ═══════════════════════════════════════════════════
    #  PULSE GENERATION
    # ═══════════════════════════════════════════════════
    st.divider()
    st.markdown("### 〜 GAUSSIAN PULSE GENERATION")

    col1, col2, col3 = st.columns(3)
    with col1:
        sigma = st.slider("PULSE WIDTH (σ)", 2.0, 12.0, 5.0, 0.5, help="Controls temporal width of Gaussian pulse")
    with col2:
        noise_db = st.slider("NOISE LEVEL (dB)", 0, 30, 12, 1, help="Higher = more noise masking")
    with col3:
        spb = st.slider("SAMPLES/BIT", 32, 128, 64, 16, help="Temporal resolution per bit")

    noise_power = 10 ** (-noise_db / 20)

    # Template pulse preview
    template = gaussian_pulse(sigma, spb)
    fig_pulse = plot_waveform(template, color='#00ff41',
                              title=f'TEMPLATE GAUSSIAN PULSE  │  σ = {sigma}  │  {spb} samples/bit')
    st.pyplot(fig_pulse)

    math_insight(
        "GAUSSIAN PULSE FORMULA",
        r"p(t) = e^{\displaystyle -\frac{t^2}{2\sigma^2}}",
        "A sub-nanosecond Gaussian pulse. The narrow time duration causes its energy to spread "
        "across a massive frequency range (Time-Frequency Uncertainty Principle)."
    )

    math_insight(
        "SCALING PROPERTY — STEALTH MECHANISM",
        r"\mathcal{F}\{p(at)\} = \frac{1}{|a|}\,\hat{p}\!\left(\frac{\xi}{a}\right) "
        r"\;\;\Rightarrow\;\; \text{Small } \sigma \Rightarrow \text{Wide bandwidth } \Rightarrow \text{Flat spectrum}",
        "By compressing the pulse in time (small σ), the Fourier Transform spreads across all frequencies. "
        "The amplitude at any single frequency drops toward zero — the signal hides as background noise."
    )

    # ═══════════════════════════════════════════════════
    #  MODULE B: CHANNEL SIMULATION
    # ═══════════════════════════════════════════════════
    st.divider()
    st.markdown("### 📡 BATTLEFIELD CHANNEL SIMULATION")
    st.markdown('<span style="color:#ff8c00;font-size:0.8rem">MODULE B — AWGN Channel & Tactical Transmission</span>', unsafe_allow_html=True)

    if st.button("⬡ GENERATE & TRANSMIT SIGNAL", type="primary", use_container_width=True):
        with st.spinner("Generating pulse train and simulating battlefield channel..."):
            # Generate signals
            clean_signal = generate_signal(polarities, sigma, spb)
            noise = generate_awgn(len(clean_signal), noise_power)
            noisy_signal = add_signals(clean_signal, noise)
            snr = compute_snr(clean_signal, noise)

            # Store in session
            st.session_state['signal_generated'] = True
            st.session_state['clean_signal'] = clean_signal
            st.session_state['noise'] = noise
            st.session_state['noisy_signal'] = noisy_signal
            st.session_state['snr'] = snr
            st.session_state['sigma'] = sigma
            st.session_state['spb'] = spb
            st.session_state['noise_power'] = noise_power
            st.session_state['num_bits'] = len(polarities)

    if st.session_state.get('signal_generated'):
        clean_signal = st.session_state['clean_signal']
        noise = st.session_state['noise']
        noisy_signal = st.session_state['noisy_signal']
        snr = st.session_state['snr']

        # Plot clean signal
        fig_clean = plot_waveform(clean_signal, color='#00ff41',
                                  title='s(t) — CLEAN PULSE TRAIN (HIDDEN)')
        st.pyplot(fig_clean)

        # Plot noisy signal
        fig_noisy = plot_waveform(noisy_signal, color='#00e5ff',
                                  title='r(t) = s(t) + n(t) — NOISE-MASKED SIGNAL')
        st.pyplot(fig_noisy)

        # Comparison overlay
        fig_comp = plot_comparison(clean_signal, noisy_signal,
                                   color1='#00ff41', color2='#ff8c00',
                                   label1='Clean Signal s(t)', label2='Noisy Signal r(t)',
                                   title='SIGNAL COMPARISON — CLEAN vs INTERCEPTED')
        st.pyplot(fig_comp)

        status_line(f"Measured SNR: <strong>{snr:.2f} dB</strong>", 'amber')

        math_insight(
            "CHANNEL MODEL",
            r"r(t) = s(t) + n(t), \quad n(t) \sim \mathcal{N}(0,\,\sigma_n^2)",
            "The clean pulse train is corrupted by Additive White Gaussian Noise (AWGN), "
            "simulating real battlefield electromagnetic interference. To any interceptor, "
            "the transmitted signal appears as random thermal noise."
        )

        # Raw data preview
        with st.expander("🗄️ RAW DATABASE CONTENT (appears as random numbers)"):
            preview = noisy_signal[:30]
            st.code(f"[{', '.join(f'{v:.6f}' for v in preview)}, ...]\n\n"
                    f"Total samples: {len(noisy_signal)}\n"
                    f"To any observer: indistinguishable from random noise.",
                    language="text")

        # ─── TRANSMIT ───
        st.divider()
        if st.button("◈◈ STORE IN TACTICAL DATABASE ◈◈", type="primary", use_container_width=True):
            save_to_database({
                'noisy_signal': noisy_signal,
                'clean_signal': clean_signal,
                'noise': noise,
                'sigma': st.session_state['sigma'],
                'samples_per_bit': st.session_state['spb'],
                'num_bits': st.session_state['num_bits'],
                'noise_power': st.session_state['noise_power'],
            })
            st.balloons()
            status_line("Signal stored in tactical database. Proceed to <strong>📡 Tactical Receiver</strong>.", 'green')
            st.success("✅ Transmission complete! Navigate to **📡 Tactical Receiver** in the sidebar.")

else:
    st.info("⬆ Enter a message above to begin encoding.")

st.divider()
st.markdown(
    '<p style="text-align:center;color:#3d6b50;font-size:0.7rem;letter-spacing:2px">'
    'CLASSIFIED • SENDER MODULE • AUTHORIZED PERSONNEL ONLY</p>',
    unsafe_allow_html=True
)
