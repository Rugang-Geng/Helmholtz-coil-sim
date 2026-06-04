"""Pure-physics helpers for the thick Helmholtz coil pair.

No widgets, no plt.show() — safe to import from a Streamlit app.
"""

import numpy as np
import matplotlib.pyplot as plt

MU0 = 4 * np.pi * 1e-7

copper_density = 8.96e3      # kg/m^3
aluminum_density = 2.70e3    # kg/m^3


# ------------------------------------------------------------
# Step 1: field from a single circular loop along central axis
# ------------------------------------------------------------
def B_single_loop_z(z, D, I):
    R = D / 2
    return MU0 * I * R**2 / (2 * (R**2 + z**2)**1.5)


# ------------------------------------------------------------
# Step 2: field from one thick coil
# ------------------------------------------------------------
def B_thick_coil_z(z, D_in, D_wire, N_width, N_depth, I, z_center=0.0):
    z = np.asarray(z)
    W = N_width * D_wire
    Bz_total = np.zeros_like(z, dtype=float)

    for i_width in range(N_width):
        z_loop = z_center - W / 2 + (i_width + 0.5) * D_wire
        for i_depth in range(N_depth):
            D_loop = D_in + (i_depth + 0.5) * D_wire
            Bz_total += B_single_loop_z(z - z_loop, D_loop, I)

    return Bz_total


# ------------------------------------------------------------
# Step 3: field from a pair of thick coils
# ------------------------------------------------------------
def B_thick_helmholtz_pair_z(z, D_in, D_wire, N_width, N_depth, I, Gap_eff):
    z_left = -Gap_eff / 2
    z_right = +Gap_eff / 2

    B_left = B_thick_coil_z(z, D_in, D_wire, N_width, N_depth, I, z_center=z_left)
    B_right = B_thick_coil_z(z, D_in, D_wire, N_width, N_depth, I, z_center=z_right)
    return B_left + B_right


# ------------------------------------------------------------
# Plot: returns a Matplotlib Figure (no plt.show)
# ------------------------------------------------------------
def plot_B_thick_helmholtz_pair_z(
    D_in, D_wire, N_width, N_depth, I, Gap_eff, n_z=501
):
    B0 = B_thick_helmholtz_pair_z(
        z=0.0, D_in=D_in, D_wire=D_wire,
        N_width=N_width, N_depth=N_depth, I=I, Gap_eff=Gap_eff,
    )

    W = N_width * D_wire
    D_out = D_in + N_depth * D_wire * 2
    D_eff = 0.5 * (D_in + D_out)

    panels = [
        (np.linspace(-2e-2, 2e-2, n_z), "Wide range: z ∈ [-2 cm, +2 cm]"),
        (np.linspace(-5e-3, 5e-3, n_z), "Zoom-in: z ∈ [-5 mm, +5 mm]"),
    ]

    fig, axes = plt.subplots(2, 1, figsize=(8, 6), sharex=False)

    for ax, (z, subtitle) in zip(axes, panels):
        Bz = B_thick_helmholtz_pair_z(
            z=z, D_in=D_in, D_wire=D_wire,
            N_width=N_width, N_depth=N_depth, I=I, Gap_eff=Gap_eff,
        )
        ax.plot(z * 1000, Bz * 1e3, label="B(z) [mT]")
        ax.axhline(B0 * 1e3, linestyle="--", linewidth=1,
                   label=f"B(0) = {B0*1e3:.4f} mT")
        ax.set_xlabel(r"$z$ [mm]")
        ax.set_ylabel(r"$B(z)$ [mT]")
        ax.set_title(subtitle)
        ax.grid(True)
        ax.legend()

    fig.suptitle(
        rf"Absolute Axial Field with I = {I:0.2f} A, wire diameter = {1000*D_wire:.1f} mm, "
        rf"N = {N_width}×{N_depth} turns"
        "\n"
        rf"coil width = {100*W:.1f} cm, effective diameter = {100*D_eff:.3f} cm, "
        rf"gap = {100*Gap_eff:.3f} cm",
        fontsize=14,
    )
    fig.tight_layout()
    return fig


# ------------------------------------------------------------
# Mass estimates
# ------------------------------------------------------------
def calculate_coil_mass(D_in, D_wire, N_width, N_depth, material_density):
    total_length = 0.0
    for _ in range(N_width):
        for i_depth in range(N_depth):
            D_loop = D_in + (i_depth + 1.0) * D_wire
            total_length += np.pi * D_loop

    wire_cross_section_area = np.pi * (D_wire / 2)**2
    total_volume = total_length * wire_cross_section_area
    return total_volume * material_density


def calculate_frame_mass(D_in, N_width, N_depth, material_density,
                         D_wire=0.5e-3,
                         diameter_extend=2e-3,
                         side_wall_thickness=2e-3,
                         base_thickness=5e-3):
    width = N_width * D_wire
    depth = N_depth * D_wire

    diameter_overall = D_in + depth * 2 + diameter_extend * 2
    thickness_overall = width + side_wall_thickness * 2

    total_volume = (
        np.pi * ((diameter_overall / 2)**2 - (D_in / 2 - base_thickness)**2) * thickness_overall
        - np.pi * ((diameter_overall / 2)**2 - (D_in / 2)**2) * width
    )
    return total_volume * material_density


def total_wire_length(D_in, D_wire, N_width, N_depth):
    return sum(
        np.pi * (D_in + (i_depth + 1.0) * D_wire)
        for _ in range(N_width)
        for i_depth in range(N_depth)
    )
