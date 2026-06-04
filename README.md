# Thick Helmholtz Coil Pair — Interactive Simulator

A small [Streamlit](https://streamlit.io) app that simulates the axial magnetic
field $B(z)$ of a pair of **thick** (finite-width, finite-depth) Helmholtz
coils, and estimates the copper + aluminium-frame weight of the assembly.

![illustration](helmholtz_coil_pair.png)

## Features

- Axial field $B(z)$ of a coil pair, computed by summing circular loops over
  the full width × depth winding pattern.
- Two stacked plots: wide range ($\pm 2$ cm) and zoom-in ($\pm 5$ mm).
- Live sliders for inner diameter, wire diameter, number of turns (width and
  depth), current, and gap-adjustment factor.
- Mass estimates for the copper coil pair and the aluminium frame pair.

## Files

| File                              | Purpose                                |
| --------------------------------- | -------------------------------------- |
| `app.py`                          | Streamlit UI                           |
| `helmholtz.py`                    | Physics functions (field, mass)        |
| `requirements.txt`                | Python dependencies                    |
| `helmholtz_coil_pair.png`         | Geometry illustration shown in the app |
| `thick Helmholtz coil pair.ipynb` | Original notebook (development source) |


## Physics model

Each thick coil is discretised into `N_width × N_depth` circular loops.
For a loop of diameter $D$ carrying current $I$, the on-axis field at distance
$z$ from the loop centre is

$$
B_z(z) = \frac{\mu_0 I R^2}{2\,(R^2 + z^2)^{3/2}}, \qquad R = D/2.
$$

The total field of the coil pair is the sum over all loops in both coils,
with the two coil centres at $\pm \text{Gap}_\text{eff}/2$.
