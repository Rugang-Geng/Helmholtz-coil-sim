"""Streamlit app: interactive thick Helmholtz coil pair simulator."""

from pathlib import Path

import streamlit as st

from helmholtz import (
    plot_B_thick_helmholtz_pair_z,
    calculate_coil_mass,
    calculate_frame_mass,
    total_wire_length,
    copper_density,
    aluminum_density,
)

st.set_page_config(page_title="Thick Helmholtz Coil Pair", layout="wide")
st.title("Thick Helmholtz Coil Pair — Interactive Simulator")

# --- Sliders ---
with st.sidebar:
    st.header("Parameters")
    D_in_cm        = st.slider("Coil inner diameter D_in [cm]", 1.0, 10.0, 3.0, 0.2)
    D_wire_mm      = st.slider("Copper wire diameter D_wire [mm]", 0.1, 1.0, 0.5, 0.05)
    N_width        = st.slider("Turns along width (N_width)", 1, 20, 10, 1)
    N_depth        = st.slider("Turns along depth (N_depth)", 1, 20, 10, 1)
    I              = st.slider("Current I [A]", 0.0, 1.0, 0.3, 0.01)
    Gap_eff_factor = st.slider("Gap adjustment factor", 0.7, 1.3, 1.0, 0.01)

# --- Derived parameters ---
D_in   = D_in_cm * 1e-2
D_wire = D_wire_mm * 1e-3
D_out  = D_in + N_depth * D_wire * 2
D_eff  = 0.5 * (D_in + D_out)
Gap_eff = Gap_eff_factor * (D_eff / 2)

# --- Plot ---
fig = plot_B_thick_helmholtz_pair_z(
    D_in=D_in, D_wire=D_wire,
    N_width=N_width, N_depth=N_depth,
    I=I, Gap_eff=Gap_eff,
)
st.pyplot(fig)

# --- Bottom row: illustration + results ---
col_img, col_results = st.columns(2)

with col_img:
    img_path = Path(__file__).parent / "helmholtz_coil_pair.png"
    if img_path.exists():
        st.image(str(img_path), width=400)

with col_results:
    length_m   = total_wire_length(D_in, D_wire, N_width, N_depth)
    mass_coil  = calculate_coil_mass(D_in, D_wire, N_width, N_depth, copper_density)
    mass_frame = calculate_frame_mass(D_in, N_width, N_depth, aluminum_density,
                                      D_wire=D_wire)
    total_mass = 2 * (mass_coil + mass_frame)

    st.subheader("Calculation results")
    st.caption("Frame defaults: side wall 2.0 mm, base 5.0 mm")
    st.metric("Copper wire length (single coil)", f"{length_m:.2f} m")
    st.metric("Copper coil pair weight",          f"{2*mass_coil:.2f} kg")
    st.metric("Aluminium frame pair weight",      f"{2*mass_frame:.2f} kg")
    st.metric("Total weight",                     f"{total_mass:.2f} kg")
