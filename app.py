"""
═══════════════════════════════════════════════════════════════
  ★ STEALTH MILITARY SIGNAL COMMUNICATION SIMULATION ★
  Main Entry — Home Page
═══════════════════════════════════════════════════════════════
"""
import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from utils.dsp import inject_css

st.set_page_config(
    page_title="★ Stealth Signal Comm",
    page_icon="📡",
    layout="centered",
    initial_sidebar_state="expanded"
)

inject_css()

st.markdown("## ★ STEALTH SIGNAL COMM")
st.markdown("##### Ultra-Wideband Covert Communication Simulator")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    ### 🔒 Module A+B
    **The Stealth Sender**
    
    - Compose tactical message
    - ASCII → Binary → Polarity encoding
    - Gaussian pulse generation
    - AWGN battlefield channel
    - Transmit to tactical database
    
    👉 Navigate via the **sidebar**
    """)

with col2:
    st.markdown("""
    ### 📡 Module C
    **The Tactical Receiver**
    
    - Intercept noisy signal
    - FFT frequency analysis
    - Fourier property proofs
    - Matched filter extraction
    - Decode classified message
    
    👉 Navigate via the **sidebar**
    """)

st.divider()

st.markdown("""
<div class="math-insight">
    <h4>⬡ SYSTEM OVERVIEW</h4>
</div>
""", unsafe_allow_html=True)

st.latex(r"""
\underbrace{\text{Message}}_{\text{Text}}
\xrightarrow{\text{ASCII}}
\underbrace{[72,69,...]}_{\text{Codes}}
\xrightarrow{\text{Binary}}
\underbrace{01001000...}_{\text{Bits}}
\xrightarrow{p(t)=e^{-t^2/2\sigma^2}}
\underbrace{s(t)}_{\text{Pulses}}
\xrightarrow{+\,n(t)}
\underbrace{r(t)}_{\text{Noisy}}
""")

st.caption(
    "The simulation demonstrates how Ultra-Wideband Gaussian pulses hide data "
    "in plain sight using Time-Frequency Uncertainty. The signal's energy spreads "
    "across the entire spectrum, making it indistinguishable from thermal noise to "
    "any standard scanner. Recovery uses the **Time-Shifting**, **Linearity**, and "
    "**Convolution Theorem** properties of the Fourier Transform."
)

st.divider()
st.markdown(
    '<p style="text-align:center;color:#3d6b50;font-size:0.75rem;letter-spacing:2px">'
    'CLASSIFIED • FOR AUTHORIZED PERSONNEL ONLY</p>',
    unsafe_allow_html=True
)
