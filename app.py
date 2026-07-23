import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from src.calculators import (
    AVOGADRO_CONSTANT,
    calculate_apf,
    calculate_bragg_angle,
    calculate_coordination_number,
    calculate_interplanar_spacing,
    generate_xrd_peaks,
    calculate_lattice_parameter,
    calculate_theoretical_density,
    convert_length_from_angstrom,
    convert_length_to_angstrom,
    convert_volume_from_angstrom_cubed,
)


st.set_page_config(
    page_title="Crystal Calculator Suite",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
<style>
    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    [data-testid="stSidebar"] {
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    .hero-card {
        padding: 1.8rem 2rem;
        margin-bottom: 1.6rem;
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 20px;
        background:
            radial-gradient(
                circle at top right,
                rgba(115, 85, 255, 0.20),
                transparent 42%
            ),
            linear-gradient(
                135deg,
                rgba(45, 120, 220, 0.13),
                rgba(125, 60, 215, 0.08)
            );
    }

    .hero-card h1 {
        margin: 0;
        font-size: 2.7rem;
    }

    .hero-card p {
        margin-top: 0.7rem;
        margin-bottom: 0;
        font-size: 1.05rem;
        opacity: 0.82;
    }

    .section-label {
        margin-bottom: 0.45rem;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.13em;
        text-transform: uppercase;
        opacity: 0.58;
    }

    .info-card {
        padding: 1.2rem 1.3rem;
        margin-top: 1rem;
        margin-bottom: 1rem;
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 15px;
        background: rgba(255, 255, 255, 0.025);
    }

    .info-card h4 {
        margin-top: 0;
        margin-bottom: 0.6rem;
    }

    .info-card p {
        margin-bottom: 0.55rem;
    }

    .structure-badge {
        display: inline-block;
        padding: 0.32rem 0.72rem;
        margin-right: 0.35rem;
        margin-bottom: 0.35rem;
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.045);
        font-size: 0.84rem;
    }

    div[data-testid="stMetric"] {
        padding: 1rem;
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 15px;
        background: rgba(255, 255, 255, 0.025);
    }

    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
    }

    .footer-note {
        margin-top: 2.5rem;
        text-align: center;
        font-size: 0.84rem;
        opacity: 0.55;
    }

    html { scroll-behavior: smooth; }
    .stApp {
        background:
            radial-gradient(circle at 15% 5%, rgba(83, 109, 254, 0.10), transparent 28%),
            radial-gradient(circle at 90% 15%, rgba(170, 83, 255, 0.08), transparent 30%);
    }
    [data-testid="stSidebar"] > div:first-child {
        background: linear-gradient(180deg, rgba(17,24,39,.98), rgba(13,18,30,.98));
    }
    .module-strip {
        display:grid; grid-template-columns:repeat(5,minmax(0,1fr)); gap:.75rem;
        margin:0 0 1.5rem 0;
    }
    .module-pill {
        padding:.8rem .9rem; border-radius:14px;
        border:1px solid rgba(255,255,255,.09);
        background:rgba(255,255,255,.025); text-align:center;
        font-size:.83rem; opacity:.88;
    }
    .accent-card {
        padding:1.1rem 1.2rem; border-radius:16px;
        border:1px solid rgba(129,140,248,.28);
        background:linear-gradient(135deg,rgba(79,70,229,.10),rgba(147,51,234,.06));
    }
    div.stButton > button {
        border-radius:12px; min-height:2.9rem; font-weight:700;
        box-shadow:0 8px 24px rgba(0,0,0,.12);
    }
    [data-testid="stDataFrame"] { border-radius:14px; overflow:hidden; }
    @media (max-width: 900px) { .module-strip { grid-template-columns:1fr 1fr; } }
</style>
""",
    unsafe_allow_html=True,
)


STRUCTURE_REFERENCE = {
    "SC": {
        "name": "Simple Cubic",
        "coordination_number": 6,
        "ideal_apf": math.pi / 6,
        "atoms_per_cell": 1,
        "geometry_relation": "a = 2r",
        "description": (
            "A relatively open cubic structure with atoms positioned "
            "at the eight corners of the unit cell."
        ),
        "examples": "Polonium",
    },
    "BCC": {
        "name": "Body-Centered Cubic",
        "coordination_number": 8,
        "ideal_apf": math.sqrt(3) * math.pi / 8,
        "atoms_per_cell": 2,
        "geometry_relation": "a = 4r / √3",
        "description": (
            "A cubic structure containing corner atoms and one atom "
            "at the center of the unit cell."
        ),
        "examples": "α-Iron, chromium, tungsten",
    },
    "FCC": {
        "name": "Face-Centered Cubic",
        "coordination_number": 12,
        "ideal_apf": math.pi / (3 * math.sqrt(2)),
        "atoms_per_cell": 4,
        "geometry_relation": "a = 2√2r",
        "description": (
            "A close-packed cubic structure containing corner atoms "
            "and atoms at the centers of all six faces."
        ),
        "examples": "Aluminium, copper, nickel",
    },
    "HCP": {
        "name": "Hexagonal Close-Packed",
        "coordination_number": 12,
        "ideal_apf": math.pi / (3 * math.sqrt(2)),
        "atoms_per_cell": 6,
        "geometry_relation": "a = 2r, c/a ≈ 1.633",
        "description": (
            "A close-packed hexagonal structure formed from alternating "
            "layers of densely packed atoms."
        ),
        "examples": "Magnesium, titanium, zinc",
    },
}


MATERIAL_PRESETS = {
    "Custom": None,
    "Aluminium": {
        "structure": "FCC",
        "atomic_weight": 26.9815,
        "lattice_parameter": 4.0495,
    },
    "Copper": {
        "structure": "FCC",
        "atomic_weight": 63.546,
        "lattice_parameter": 3.6149,
    },
    "Nickel": {
        "structure": "FCC",
        "atomic_weight": 58.6934,
        "lattice_parameter": 3.5238,
    },
    "Alpha Iron": {
        "structure": "BCC",
        "atomic_weight": 55.845,
        "lattice_parameter": 2.8665,
    },
    "Chromium": {
        "structure": "BCC",
        "atomic_weight": 51.9961,
        "lattice_parameter": 2.884,
    },
    "Tungsten": {
        "structure": "BCC",
        "atomic_weight": 183.84,
        "lattice_parameter": 3.1652,
    },
}


X_RAY_WAVELENGTH_PRESETS = {
    "Cu Kα": 1.5406,
    "Co Kα": 1.78897,
    "Mo Kα": 0.71073,
    "Cr Kα": 2.28970,
    "Custom": None,
}


APF_REFERENCE_TABLE = pd.DataFrame(
    {
        "Structure": ["SC", "BCC", "FCC", "HCP"],
        "Ideal APF": [
            math.pi / 6,
            math.sqrt(3) * math.pi / 8,
            math.pi / (3 * math.sqrt(2)),
            math.pi / (3 * math.sqrt(2)),
        ],
        "Packing efficiency": [
            "52.36%",
            "68.02%",
            "74.05%",
            "74.05%",
        ],
        "Coordination number": [6, 8, 12, 12],
        "Effective atoms": [1, 2, 4, 6],
    }
)


def get_cube_edges():
    vertices = [
        (0, 0, 0),
        (1, 0, 0),
        (1, 1, 0),
        (0, 1, 0),
        (0, 0, 1),
        (1, 0, 1),
        (1, 1, 1),
        (0, 1, 1),
    ]

    edge_indices = [
        (0, 1),
        (1, 2),
        (2, 3),
        (3, 0),
        (4, 5),
        (5, 6),
        (6, 7),
        (7, 4),
        (0, 4),
        (1, 5),
        (2, 6),
        (3, 7),
    ]

    return [
        (vertices[start], vertices[end])
        for start, end in edge_indices
    ]


def get_cubic_atom_positions(structure):
    corners = [
        (0, 0, 0),
        (1, 0, 0),
        (1, 1, 0),
        (0, 1, 0),
        (0, 0, 1),
        (1, 0, 1),
        (1, 1, 1),
        (0, 1, 1),
    ]

    positions = list(corners)
    labels = ["Corner atom"] * len(corners)

    if structure == "BCC":
        positions.append((0.5, 0.5, 0.5))
        labels.append("Body-centered atom")

    if structure == "FCC":
        face_centers = [
            (0.5, 0.5, 0),
            (0.5, 0.5, 1),
            (0.5, 0, 0.5),
            (0.5, 1, 0.5),
            (0, 0.5, 0.5),
            (1, 0.5, 0.5),
        ]

        positions.extend(face_centers)
        labels.extend(
            ["Face-centered atom"] * len(face_centers)
        )

    return positions, labels


def create_cubic_structure_figure(structure):
    positions, labels = get_cubic_atom_positions(structure)

    figure = go.Figure()

    for start, end in get_cube_edges():
        figure.add_trace(
            go.Scatter3d(
                x=[start[0], end[0]],
                y=[start[1], end[1]],
                z=[start[2], end[2]],
                mode="lines",
                line={"width": 5},
                hoverinfo="skip",
                showlegend=False,
            )
        )

    figure.add_trace(
        go.Scatter3d(
            x=[position[0] for position in positions],
            y=[position[1] for position in positions],
            z=[position[2] for position in positions],
            mode="markers",
            marker={
                "size": 18,
                "opacity": 0.88,
                "line": {"width": 1},
            },
            text=labels,
            hovertemplate=(
                "<b>%{text}</b><br>"
                "x = %{x:.2f}<br>"
                "y = %{y:.2f}<br>"
                "z = %{z:.2f}"
                "<extra></extra>"
            ),
            showlegend=False,
        )
    )

    figure.update_layout(
        height=450,
        margin={"l": 0, "r": 0, "t": 10, "b": 0},
        scene={
            "aspectmode": "cube",
            "xaxis": {
                "showbackground": False,
                "showgrid": False,
                "zeroline": False,
                "showticklabels": False,
                "title": "",
            },
            "yaxis": {
                "showbackground": False,
                "showgrid": False,
                "zeroline": False,
                "showticklabels": False,
                "title": "",
            },
            "zaxis": {
                "showbackground": False,
                "showgrid": False,
                "zeroline": False,
                "showticklabels": False,
                "title": "",
            },
            "camera": {
                "eye": {
                    "x": 1.5,
                    "y": 1.5,
                    "z": 1.25,
                }
            },
        },
        showlegend=False,
    )

    return figure


def create_hcp_structure_figure():
    angles = [
        index * math.pi / 3
        for index in range(6)
    ]

    bottom_layer = [
        (
            math.cos(angle),
            math.sin(angle),
            0.0,
        )
        for angle in angles
    ]

    top_layer = [
        (
            math.cos(angle),
            math.sin(angle),
            1.633,
        )
        for angle in angles
    ]

    middle_layer = [
        (
            0.58 * math.cos(angle + math.pi / 6),
            0.58 * math.sin(angle + math.pi / 6),
            0.8165,
        )
        for angle in [
            0,
            2 * math.pi / 3,
            4 * math.pi / 3,
        ]
    ]

    positions = bottom_layer + top_layer + middle_layer

    labels = (
        ["Bottom-layer atom"] * 6
        + ["Top-layer atom"] * 6
        + ["Middle-layer atom"] * 3
    )

    figure = go.Figure()

    for layer in [bottom_layer, top_layer]:
        closed_layer = layer + [layer[0]]

        figure.add_trace(
            go.Scatter3d(
                x=[point[0] for point in closed_layer],
                y=[point[1] for point in closed_layer],
                z=[point[2] for point in closed_layer],
                mode="lines",
                line={"width": 5},
                hoverinfo="skip",
                showlegend=False,
            )
        )

    for bottom_point, top_point in zip(
        bottom_layer,
        top_layer,
    ):
        figure.add_trace(
            go.Scatter3d(
                x=[bottom_point[0], top_point[0]],
                y=[bottom_point[1], top_point[1]],
                z=[bottom_point[2], top_point[2]],
                mode="lines",
                line={"width": 4},
                hoverinfo="skip",
                showlegend=False,
            )
        )

    figure.add_trace(
        go.Scatter3d(
            x=[point[0] for point in positions],
            y=[point[1] for point in positions],
            z=[point[2] for point in positions],
            mode="markers",
            marker={
                "size": 17,
                "opacity": 0.9,
                "line": {"width": 1},
            },
            text=labels,
            hovertemplate=(
                "<b>%{text}</b><br>"
                "x = %{x:.2f}<br>"
                "y = %{y:.2f}<br>"
                "z = %{z:.2f}"
                "<extra></extra>"
            ),
            showlegend=False,
        )
    )

    figure.update_layout(
        height=450,
        margin={"l": 0, "r": 0, "t": 10, "b": 0},
        scene={
            "aspectmode": "data",
            "xaxis": {
                "showbackground": False,
                "showgrid": False,
                "zeroline": False,
                "showticklabels": False,
                "title": "",
            },
            "yaxis": {
                "showbackground": False,
                "showgrid": False,
                "zeroline": False,
                "showticklabels": False,
                "title": "",
            },
            "zaxis": {
                "showbackground": False,
                "showgrid": False,
                "zeroline": False,
                "showticklabels": False,
                "title": "",
            },
        },
        showlegend=False,
    )

    return figure


def create_structure_figure(structure):
    if structure == "HCP":
        return create_hcp_structure_figure()

    return create_cubic_structure_figure(structure)


def create_apf_chart(selected_structure):
    structures = ["SC", "BCC", "FCC", "HCP"]

    values = [
        float(
            STRUCTURE_REFERENCE[item]["ideal_apf"]
        )
        for item in structures
    ]

    figure = go.Figure(
        go.Bar(
            x=structures,
            y=values,
            text=[
                f"{value:.4f}"
                for value in values
            ],
            textposition="outside",
            customdata=[
                value * 100
                for value in values
            ],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "APF: %{y:.4f}<br>"
                "Efficiency: %{customdata:.2f}%"
                "<extra></extra>"
            ),
        )
    )

    figure.add_trace(
        go.Scatter(
            x=[selected_structure],
            y=[
                float(
                    STRUCTURE_REFERENCE[
                        selected_structure
                    ]["ideal_apf"]
                )
            ],
            mode="markers",
            marker={
                "size": 28,
                "symbol": "circle-open",
                "line": {"width": 3},
            },
            hoverinfo="skip",
            showlegend=False,
        )
    )

    figure.update_layout(
        height=360,
        margin={"l": 10, "r": 10, "t": 35, "b": 10},
        yaxis={
            "title": "Atomic Packing Factor",
            "range": [0, 0.82],
        },
        xaxis={
            "title": "Crystal Structure",
        },
        showlegend=False,
    )

    return figure


def scroll_to_results(anchor_id: str) -> None:
    """Render a result anchor and smoothly scroll the page to it."""
    st.markdown(
        f'<div id="{anchor_id}"></div>',
        unsafe_allow_html=True,
    )

    components.html(
        f"""
        <script>
            setTimeout(() => {{
                const target = window.parent.document.getElementById(
                    "{anchor_id}"
                );

                if (target) {{
                    target.scrollIntoView({{
                        behavior: "smooth",
                        block: "start"
                    }});
                }}
            }}, 150);
        </script>
        """,
        height=0,
    )


def show_structure_card(structure):
    structure_data = STRUCTURE_REFERENCE[structure]

    structure_name = str(
        structure_data["name"]
    )

    description = str(
        structure_data["description"]
    )

    relation = str(
        structure_data["geometry_relation"]
    )

    coordination_number = int(
        structure_data["coordination_number"]
    )

    examples = str(
        structure_data["examples"]
    )

    st.markdown(
        f"""
<div class="info-card">
    <div class="section-label">Selected Structure</div>
    <h4>{structure} — {structure_name}</h4>
    <p>{description}</p>
    <p><strong>Geometry:</strong> {relation}</p>
    <p>
        <strong>Coordination number:</strong>
        {coordination_number}
    </p>
    <p><strong>Examples:</strong> {examples}</p>
</div>
""",
        unsafe_allow_html=True,
    )


st.sidebar.title("Calculators")

calculator = st.sidebar.selectbox(
    "Choose a calculator",
    [
        "Atomic Packing Factor",
        "Theoretical Density",
        "Interplanar Spacing",
        "Bragg Law",
        "XRD Peak Calculator",
        "Coordination Number",
    ],
)

st.sidebar.divider()

st.sidebar.markdown(
    """
### Crystal Calculator Suite

**Complete toolkit**

- Atomic Packing Factor
- Theoretical Density
- Interplanar Spacing
- Bragg Law
- XRD Peak Calculator
- Coordination Number
"""
)

st.sidebar.caption(
    "Python · Streamlit · Plotly · Pandas · Pytest"
)


st.markdown(
    """
<div class="hero-card">
    <div class="section-label">Materials Engineering Toolkit</div>
    <h1>Crystal Calculator Suite</h1>
    <p>
        Interactive engineering calculators for crystallography,
        crystal geometry and materials science.
    </p>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="module-strip">
  <div class="module-pill">⚛ Crystal geometry</div>
  <div class="module-pill">◫ Unit-cell metrics</div>
  <div class="module-pill">⌁ Diffraction</div>
  <div class="module-pill">▥ XRD pattern</div>
  <div class="module-pill">⬡ Atomic neighbours</div>
</div>
""",
    unsafe_allow_html=True,
)

if calculator == "Atomic Packing Factor":
    st.header("Atomic Packing Factor")

    st.write(
        "Calculate the fraction of an ideal unit cell occupied "
        "by atoms."
    )

    input_column, model_column = st.columns(
        [0.95, 1.05],
        gap="large",
    )

    with input_column:
        st.subheader("Calculator Inputs")

        structure = st.selectbox(
            "Crystal structure",
            ["SC", "BCC", "FCC", "HCP"],
            key="apf_structure",
        )

        atomic_radius = st.number_input(
            "Atomic radius",
            min_value=0.001,
            value=1.0,
            step=0.1,
            format="%.4f",
            key="apf_radius",
        )

        unit = st.selectbox(
            "Radius unit",
            ["Å", "pm", "nm"],
            key="apf_unit",
        )

        calculate_button = st.button(
            "Calculate APF",
            type="primary",
            use_container_width=True,
            key="apf_button",
        )

        show_structure_card(structure)

    with model_column:
        st.subheader("Interactive Unit Cell")

        st.plotly_chart(
            create_structure_figure(structure),
            use_container_width=True,
            key=f"apf_unit_cell_{structure}",
            config={
                "displaylogo": False,
                "scrollZoom": True,
            },
        )

        st.caption(
            "Drag to rotate, scroll to zoom and hover over atoms."
        )

    st.divider()

    formula_column, variable_column = st.columns(2)

    with formula_column:
        st.subheader("General Formula")

        st.latex(
            r"""
            \mathrm{APF}
            =
            \frac{
            N\left(\frac{4}{3}\pi r^3\right)
            }{
            V_{\mathrm{cell}}
            }
            """
        )

    with variable_column:
        st.subheader("Formula Variables")

        st.markdown(
            """
- **N:** effective atoms per unit cell
- **r:** atomic radius
- **Vcell:** unit-cell volume
- **APF:** atomic packing factor
"""
        )

    if calculate_button:
        try:
            radius_angstrom = convert_length_to_angstrom(
                value=atomic_radius,
                unit=unit,
            )

            result = calculate_apf(
                structure=structure,
                atomic_radius=radius_angstrom,
            )

            lattice_parameter_display = (
                convert_length_from_angstrom(
                    value=result.lattice_parameter,
                    unit=unit,
                )
            )

            cell_volume_display = (
                convert_volume_from_angstrom_cubed(
                    value=result.unit_cell_volume,
                    unit=unit,
                )
            )

            atomic_volume_display = (
                convert_volume_from_angstrom_cubed(
                    value=result.total_atomic_volume,
                    unit=unit,
                )
            )

            apf = float(
                result.atomic_packing_factor
            )

            theoretical_apf = float(
                result.theoretical_apf
            )

            packing_efficiency = apf * 100
            empty_volume = 100 - packing_efficiency

            scroll_to_results("apf-results")
            st.success("✓ Calculation completed successfully.")
            st.divider()
            st.header("Results")

            metric_1, metric_2, metric_3, metric_4 = (
                st.columns(4)
            )

            metric_1.metric(
                "Atomic Packing Factor",
                f"{apf:.4f}",
            )

            metric_2.metric(
                "Packing Efficiency",
                f"{packing_efficiency:.2f}%",
            )

            metric_3.metric(
                "Unoccupied Volume",
                f"{empty_volume:.2f}%",
            )

            metric_4.metric(
                "Atoms per Unit Cell",
                f"{result.atoms_per_unit_cell:g}",
            )

            geometry_1, geometry_2, geometry_3 = (
                st.columns(3)
            )

            geometry_1.metric(
                f"Lattice Parameter ({unit})",
                f"{lattice_parameter_display:.4f}",
            )

            geometry_2.metric(
                f"Unit-Cell Volume ({unit}³)",
                f"{cell_volume_display:.4f}",
            )

            geometry_3.metric(
                f"Total Atomic Volume ({unit}³)",
                f"{atomic_volume_display:.4f}",
            )

            if abs(apf - theoretical_apf) < 1e-6:
                st.success(
                    "The calculated APF agrees with the ideal "
                    "theoretical result."
                )
            else:
                st.warning(
                    "The result differs from the ideal reference."
                )

            interpretation_tab, steps_tab, comparison_tab = (
                st.tabs(
                    [
                        "Engineering Interpretation",
                        "Step-by-Step Calculation",
                        "Structure Comparison",
                    ]
                )
            )

            with interpretation_tab:
                left_tab, right_tab = st.columns(2)

                with left_tab:
                    st.subheader("Interpretation")

                    st.write(
                        f"Approximately "
                        f"**{packing_efficiency:.2f}%** of the "
                        f"ideal {structure} unit-cell volume is "
                        "occupied by atoms."
                    )

                    st.write(
                        f"The remaining **{empty_volume:.2f}%** "
                        "represents unoccupied space."
                    )

                with right_tab:
                    st.subheader("APF Comparison")

                    st.plotly_chart(
                        create_apf_chart(structure),
                        use_container_width=True,
                        key=(
                            f"apf_interpretation_chart_"
                            f"{structure}"
                        ),
                        config={
                            "displaylogo": False,
                        },
                    )

            with steps_tab:
                st.subheader("1. Input Radius")

                st.latex(
                    rf"""
                    r =
                    {atomic_radius:.4f}\,
                    \mathrm{{{unit}}}
                    """
                )

                st.subheader("2. Base-Unit Conversion")

                st.latex(
                    rf"""
                    r =
                    {radius_angstrom:.6f}\,
                    \mathrm{{\mathring{{A}}}}
                    """
                )

                st.subheader("3. Lattice Parameter")

                if structure == "SC":
                    st.latex(r"a = 2r")

                elif structure == "BCC":
                    st.latex(
                        r"a = \frac{4r}{\sqrt{3}}"
                    )

                elif structure == "FCC":
                    st.latex(
                        r"a = 2\sqrt{2}\,r"
                    )

                else:
                    st.latex(
                        r"""
                        a = 2r,
                        \qquad
                        \frac{c}{a} = \sqrt{\frac{8}{3}}
                        """
                    )

                st.latex(
                    rf"""
                    a =
                    {lattice_parameter_display:.4f}\,
                    \mathrm{{{unit}}}
                    """
                )

                st.subheader("4. Unit-Cell Volume")

                st.latex(
                    rf"""
                    V_{{\mathrm{{cell}}}}
                    =
                    {cell_volume_display:.4f}\,
                    \mathrm{{{unit}^3}}
                    """
                )

                st.subheader("5. Total Atomic Volume")

                st.latex(
                    rf"""
                    V_{{\mathrm{{atoms}}}}
                    =
                    {atomic_volume_display:.4f}\,
                    \mathrm{{{unit}^3}}
                    """
                )

                st.subheader("6. Atomic Packing Factor")

                st.latex(
                    rf"""
                    \mathrm{{APF}}
                    =
                    \frac{{
                    {atomic_volume_display:.4f}
                    }}{{
                    {cell_volume_display:.4f}
                    }}
                    =
                    {apf:.4f}
                    """
                )

            with comparison_tab:
                st.dataframe(
                    APF_REFERENCE_TABLE,
                    use_container_width=True,
                    hide_index=True,
                )

                st.plotly_chart(
                    create_apf_chart(structure),
                    use_container_width=True,
                    key=f"apf_reference_chart_{structure}",
                    config={
                        "displaylogo": False,
                    },
                )

        except ValueError as error:
            st.error(
                f"Calculation error: {error}"
            )


elif calculator == "Theoretical Density":
    st.header("Theoretical Density")

    st.write(
        "Calculate ideal crystal density from atomic weight, "
        "unit-cell geometry and atoms per unit cell."
    )

    input_column, model_column = st.columns(
        [0.95, 1.05],
        gap="large",
    )

    with input_column:
        st.subheader("Calculator Inputs")

        preset_name = st.selectbox(
            "Material preset",
            list(MATERIAL_PRESETS),
            key="density_preset",
        )

        preset = MATERIAL_PRESETS[preset_name]

        default_structure = (
            preset["structure"]
            if preset is not None
            else "FCC"
        )

        structure_options = [
            "SC",
            "BCC",
            "FCC",
            "HCP",
        ]

        structure = st.selectbox(
            "Crystal structure",
            structure_options,
            index=structure_options.index(
                default_structure
            ),
            key="density_structure",
        )

        default_atomic_weight = (
            float(preset["atomic_weight"])
            if preset is not None
            else 26.9815
        )

        atomic_weight = st.number_input(
            "Atomic weight (g/mol)",
            min_value=0.001,
            value=default_atomic_weight,
            step=0.1,
            format="%.4f",
            key="density_atomic_weight",
        )

        input_method = st.radio(
            "Geometric input",
            [
                "Lattice parameter",
                "Atomic radius",
            ],
            horizontal=True,
            key="density_input_method",
        )

        length_unit = st.selectbox(
            "Length unit",
            ["Å", "pm", "nm"],
            key="density_unit",
        )

        if input_method == "Lattice parameter":
            default_lattice_parameter = (
                float(preset["lattice_parameter"])
                if preset is not None
                else 4.0
            )

            geometric_value = st.number_input(
                "Lattice parameter",
                min_value=0.001,
                value=default_lattice_parameter,
                step=0.1,
                format="%.4f",
                key="density_lattice_parameter",
            )

        else:
            geometric_value = st.number_input(
                "Atomic radius",
                min_value=0.001,
                value=1.4,
                step=0.1,
                format="%.4f",
                key="density_atomic_radius",
            )

        calculate_density_button = st.button(
            "Calculate Density",
            type="primary",
            use_container_width=True,
            key="density_button",
        )

        show_structure_card(structure)

    with model_column:
        st.subheader("Interactive Unit Cell")

        st.plotly_chart(
            create_structure_figure(structure),
            use_container_width=True,
            key=f"density_unit_cell_{structure}",
            config={
                "displaylogo": False,
                "scrollZoom": True,
            },
        )

        st.caption(
            "The displayed model represents the selected "
            "ideal crystal structure."
        )

    st.divider()

    formula_column, variable_column = st.columns(2)

    with formula_column:
        st.subheader("Density Formula")

        st.latex(
            r"""
            \rho
            =
            \frac{
            nA
            }{
            V_{\mathrm{cell}}N_A
            }
            """
        )

    with variable_column:
        st.subheader("Formula Variables")

        st.markdown(
            """
- **ρ:** theoretical density in g/cm³
- **n:** atoms per unit cell
- **A:** atomic weight in g/mol
- **Vcell:** unit-cell volume in cm³
- **NA:** Avogadro constant
"""
        )

    if calculate_density_button:
        try:
            if input_method == "Lattice parameter":
                lattice_parameter_angstrom = (
                    convert_length_to_angstrom(
                        value=geometric_value,
                        unit=length_unit,
                    )
                )

                atomic_radius_angstrom = None

            else:
                atomic_radius_angstrom = (
                    convert_length_to_angstrom(
                        value=geometric_value,
                        unit=length_unit,
                    )
                )

                lattice_parameter_angstrom = (
                    calculate_lattice_parameter(
                        structure=structure,
                        atomic_radius=atomic_radius_angstrom,
                    )
                )

            density_result = calculate_theoretical_density(
                structure=structure,
                atomic_weight=atomic_weight,
                lattice_parameter=(
                    lattice_parameter_angstrom
                ),
            )

            display_lattice_parameter = (
                convert_length_from_angstrom(
                    value=lattice_parameter_angstrom,
                    unit=length_unit,
                )
            )

            display_unit_cell_volume = (
                convert_volume_from_angstrom_cubed(
                    value=(
                        density_result
                        .unit_cell_volume_angstrom_cubed
                    ),
                    unit=length_unit,
                )
            )

            scroll_to_results("density-results")
            st.success("✓ Calculation completed successfully.")
            st.divider()
            st.header("Results")

            metric_1, metric_2, metric_3, metric_4 = (
                st.columns(4)
            )

            metric_1.metric(
                "Theoretical Density",
                (
                    f"{density_result.theoretical_density:.4f} "
                    "g/cm³"
                ),
            )

            metric_2.metric(
                "Atoms per Unit Cell",
                (
                    f"{density_result.atoms_per_unit_cell:g}"
                ),
            )

            metric_3.metric(
                f"Lattice Parameter ({length_unit})",
                f"{display_lattice_parameter:.4f}",
            )

            metric_4.metric(
                f"Unit-Cell Volume ({length_unit}³)",
                f"{display_unit_cell_volume:.4f}",
            )

            mass_column, volume_column = st.columns(2)

            mass_column.metric(
                "Mass per Unit Cell",
                (
                    f"{density_result.mass_per_unit_cell_grams:.4e} "
                    "g"
                ),
            )

            volume_column.metric(
                "Unit-Cell Volume",
                (
                    f"{density_result.unit_cell_volume_cm_cubed:.4e} "
                    "cm³"
                ),
            )

            interpretation_tab, steps_tab = st.tabs(
                [
                    "Engineering Interpretation",
                    "Step-by-Step Calculation",
                ]
            )

            with interpretation_tab:
                st.subheader("Interpretation")

                st.write(
                    f"The ideal theoretical density is "
                    f"**{density_result.theoretical_density:.4f} "
                    "g/cm³**."
                )

                st.write(
                    "This value assumes a perfect crystal with no "
                    "vacancies, pores, impurities, defects or thermal "
                    "expansion effects."
                )

                if preset_name != "Custom":
                    st.success(
                        f"The selected preset represents "
                        f"{preset_name}."
                    )

                st.markdown(
                    f"""
<div class="info-card">
    <h4>Calculation summary</h4>
    <p>
        <strong>Structure:</strong>
        {density_result.structure}
    </p>
    <p>
        <strong>Atomic weight:</strong>
        {density_result.atomic_weight:.4f} g/mol
    </p>
    <p>
        <strong>Atoms per unit cell:</strong>
        {density_result.atoms_per_unit_cell:g}
    </p>
    <p>
        <strong>Avogadro constant:</strong>
        6.02214076 × 10²³ mol⁻¹
    </p>
</div>
""",
                    unsafe_allow_html=True,
                )

            with steps_tab:
                st.subheader("1. Atomic Weight")

                st.latex(
                    rf"""
                    A =
                    {atomic_weight:.4f}\,
                    \mathrm{{g\,mol^{{-1}}}}
                    """
                )

                st.subheader("2. Atoms per Unit Cell")

                atoms_per_cell_text = (
                    f"{density_result.atoms_per_unit_cell:g}"
                )

                st.latex(
                    rf"""
                    n = {atoms_per_cell_text}
                    """
                )

                if atomic_radius_angstrom is not None:
                    st.subheader(
                        "3. Radius-to-Lattice Conversion"
                    )

                    st.latex(
                        rf"""
                        r =
                        {atomic_radius_angstrom:.6f}\,
                        \mathrm{{\mathring{{A}}}}
                        """
                    )

                st.subheader("4. Lattice Parameter")

                st.latex(
                    rf"""
                    a =
                    {lattice_parameter_angstrom:.6f}\,
                    \mathrm{{\mathring{{A}}}}
                    """
                )

                st.subheader("5. Unit-Cell Volume")

                volume_angstrom_text = (
                    f"{density_result.unit_cell_volume_angstrom_cubed:.6f}"
                )

                st.latex(
                    rf"""
                    V_{{\mathrm{{cell}}}}
                    =
                    {volume_angstrom_text}\,
                    \mathrm{{\mathring{{A}}^3}}
                    """
                )

                volume_cm_text = (
                    f"{density_result.unit_cell_volume_cm_cubed:.6e}"
                )

                st.latex(
                    rf"""
                    V_{{\mathrm{{cell}}}}
                    =
                    {volume_cm_text}\,
                    \mathrm{{cm^3}}
                    """
                )

                st.subheader("6. Mass per Unit Cell")

                st.latex(
                    rf"""
                    m_{{\mathrm{{cell}}}}
                    =
                    \frac{{
                    nA
                    }}{{
                    N_A
                    }}
                    """
                )

                mass_cell_text = (
                    f"{density_result.mass_per_unit_cell_grams:.6e}"
                )

                st.latex(
                    rf"""
                    m_{{\mathrm{{cell}}}}
                    =
                    {mass_cell_text}\,
                    \mathrm{{g}}
                    """
                )

                st.subheader("7. Theoretical Density")

                density_text = (
                    f"{density_result.theoretical_density:.4f}"
                )

                st.latex(
                    rf"""
                    \rho
                    =
                    \frac{{
                    m_{{\mathrm{{cell}}}}
                    }}{{
                    V_{{\mathrm{{cell}}}}
                    }}
                    =
                    {density_text}\,
                    \mathrm{{g\,cm^{{-3}}}}
                    """
                )

                st.caption(
                    f"Avogadro constant used: "
                    f"{AVOGADRO_CONSTANT:.8e} mol⁻¹"
                )

        except ValueError as error:
            st.error(
                f"Calculation error: {error}"
            )


elif calculator == "Interplanar Spacing":
    st.header("Interplanar Spacing")

    st.write(
        "Calculate the distance between equivalent crystallographic "
        "planes in cubic crystal structures."
    )

    input_column, model_column = st.columns(
        [0.95, 1.05],
        gap="large",
    )

    with input_column:
        st.subheader("Calculator Inputs")

        structure = st.selectbox(
            "Cubic crystal structure",
            ["SC", "BCC", "FCC"],
            key="spacing_structure",
        )

        lattice_parameter = st.number_input(
            "Lattice parameter",
            min_value=0.001,
            value=4.0,
            step=0.1,
            format="%.4f",
            key="spacing_lattice_parameter",
        )

        length_unit = st.selectbox(
            "Length unit",
            ["Å", "pm", "nm"],
            key="spacing_unit",
        )

        st.markdown("#### Miller Indices")

        h_column, k_column, l_column = st.columns(3)

        with h_column:
            h = st.number_input(
                "h",
                value=1,
                step=1,
                format="%d",
                key="spacing_h",
            )

        with k_column:
            k = st.number_input(
                "k",
                value=1,
                step=1,
                format="%d",
                key="spacing_k",
            )

        with l_column:
            l = st.number_input(
                "l",
                value=1,
                step=1,
                format="%d",
                key="spacing_l",
            )

        calculate_spacing_button = st.button(
            "Calculate d-Spacing",
            type="primary",
            use_container_width=True,
            key="spacing_button",
        )

        show_structure_card(structure)

    with model_column:
        st.subheader("Interactive Unit Cell")

        st.plotly_chart(
            create_structure_figure(structure),
            use_container_width=True,
            key=f"spacing_unit_cell_{structure}",
            config={
                "displaylogo": False,
                "scrollZoom": True,
            },
        )

        st.caption(
            "The current model shows the selected cubic unit cell. "
            "A dedicated plane overlay can be added in a later version."
        )

    st.divider()

    formula_column, variable_column = st.columns(2)

    with formula_column:
        st.subheader("Cubic d-Spacing Formula")

        st.latex(
            r"""
            d_{hkl}
            =
            \frac{a}{\sqrt{h^2+k^2+l^2}}
            """
        )

    with variable_column:
        st.subheader("Formula Variables")

        st.markdown(
            """
- **d₍ₕₖₗ₎:** spacing between equivalent (hkl) planes
- **a:** cubic lattice parameter
- **h, k, l:** Miller indices
- The **(000)** plane is undefined
"""
        )

    if calculate_spacing_button:
        try:
            lattice_parameter_angstrom = (
                convert_length_to_angstrom(
                    value=lattice_parameter,
                    unit=length_unit,
                )
            )

            spacing_result = calculate_interplanar_spacing(
                structure=structure,
                lattice_parameter=lattice_parameter_angstrom,
                h=h,
                k=k,
                l=l,
            )

            spacing_display = convert_length_from_angstrom(
                value=spacing_result.interplanar_spacing,
                unit=length_unit,
            )

            plane_label = (
                f"({spacing_result.h}"
                f"{spacing_result.k}"
                f"{spacing_result.l})"
            )

            scroll_to_results("spacing-results")
            st.success("✓ Calculation completed successfully.")
            st.divider()
            st.header("Results")

            metric_1, metric_2, metric_3, metric_4 = (
                st.columns(4)
            )

            metric_1.metric(
                "Interplanar Spacing",
                f"{spacing_display:.6f} {length_unit}",
            )

            metric_2.metric(
                "Crystal Plane",
                plane_label,
            )

            metric_3.metric(
                f"Lattice Parameter ({length_unit})",
                f"{lattice_parameter:.4f}",
            )

            metric_4.metric(
                "h² + k² + l²",
                str(
                    spacing_result
                    .miller_index_squared_sum
                ),
            )

            interpretation_tab, steps_tab, comparison_tab = (
                st.tabs(
                    [
                        "Engineering Interpretation",
                        "Step-by-Step Calculation",
                        "Plane Comparison",
                    ]
                )
            )

            with interpretation_tab:
                st.subheader("Interpretation")

                st.write(
                    f"The spacing between adjacent equivalent "
                    f"**{plane_label}** planes is "
                    f"**{spacing_display:.6f} {length_unit}**."
                )

                st.write(
                    "For the same lattice parameter, increasing "
                    "h² + k² + l² produces a smaller d-spacing."
                )

                st.write(
                    "In X-ray diffraction, d-spacing is connected "
                    "to diffraction angle through Bragg's law. "
                    "Whether a reflection is allowed also depends "
                    "on the crystal structure's selection rules."
                )

                st.info(
                    "This module calculates geometric plane spacing. "
                    "The next Bragg-law module will convert d-spacing "
                    "into theoretical diffraction angles."
                )

            with steps_tab:
                st.subheader("1. Selected Plane")

                st.latex(
                    rf"""
                    (hkl) = {plane_label}
                    """
                )

                st.subheader("2. Lattice Parameter Conversion")

                st.latex(
                    rf"""
                    a =
                    {lattice_parameter:.6f}\,
                    \mathrm{{{length_unit}}}
                    =
                    {lattice_parameter_angstrom:.6f}\,
                    \mathrm{{\mathring{{A}}}}
                    """
                )

                st.subheader("3. Miller-Index Term")

                squared_sum = (
                    spacing_result
                    .miller_index_squared_sum
                )

                st.latex(
                    rf"""
                    h^2+k^2+l^2
                    =
                    ({spacing_result.h})^2
                    +
                    ({spacing_result.k})^2
                    +
                    ({spacing_result.l})^2
                    =
                    {squared_sum}
                    """
                )

                st.subheader("4. Interplanar Spacing")

                spacing_angstrom_text = (
                    f"{spacing_result.interplanar_spacing:.6f}"
                )

                st.latex(
                    rf"""
                    d_{{{spacing_result.h}{spacing_result.k}{spacing_result.l}}}
                    =
                    \frac{{
                    {lattice_parameter_angstrom:.6f}
                    }}{{
                    \sqrt{{{squared_sum}}}
                    }}
                    =
                    {spacing_angstrom_text}\,
                    \mathrm{{\mathring{{A}}}}
                    """
                )

                st.latex(
                    rf"""
                    d_{{{spacing_result.h}{spacing_result.k}{spacing_result.l}}}
                    =
                    {spacing_display:.6f}\,
                    \mathrm{{{length_unit}}}
                    """
                )

            with comparison_tab:
                reference_planes = [
                    (1, 0, 0),
                    (1, 1, 0),
                    (1, 1, 1),
                    (2, 0, 0),
                    (2, 2, 0),
                ]

                comparison_rows = []

                for plane_h, plane_k, plane_l in reference_planes:
                    plane_result = (
                        calculate_interplanar_spacing(
                            structure=structure,
                            lattice_parameter=(
                                lattice_parameter_angstrom
                            ),
                            h=plane_h,
                            k=plane_k,
                            l=plane_l,
                        )
                    )

                    plane_spacing = (
                        convert_length_from_angstrom(
                            value=(
                                plane_result
                                .interplanar_spacing
                            ),
                            unit=length_unit,
                        )
                    )

                    comparison_rows.append(
                        {
                            "Plane": (
                                f"({plane_h}"
                                f"{plane_k}"
                                f"{plane_l})"
                            ),
                            "h² + k² + l²": (
                                plane_result
                                .miller_index_squared_sum
                            ),
                            f"d-spacing ({length_unit})": (
                                plane_spacing
                            ),
                        }
                    )

                comparison_table = pd.DataFrame(
                    comparison_rows
                )

                st.dataframe(
                    comparison_table,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        f"d-spacing ({length_unit})": (
                            st.column_config.NumberColumn(
                                format="%.6f"
                            )
                        )
                    },
                )

                comparison_figure = go.Figure(
                    go.Bar(
                        x=comparison_table["Plane"],
                        y=comparison_table[
                            f"d-spacing ({length_unit})"
                        ],
                        text=[
                            f"{value:.4f}"
                            for value in comparison_table[
                                f"d-spacing ({length_unit})"
                            ]
                        ],
                        textposition="outside",
                        hovertemplate=(
                            "<b>%{x}</b><br>"
                            "d-spacing: %{y:.6f} "
                            f"{length_unit}"
                            "<extra></extra>"
                        ),
                    )
                )

                comparison_figure.update_layout(
                    height=360,
                    margin={
                        "l": 10,
                        "r": 10,
                        "t": 35,
                        "b": 10,
                    },
                    xaxis={
                        "title": "Crystallographic Plane",
                    },
                    yaxis={
                        "title": (
                            f"Interplanar Spacing "
                            f"({length_unit})"
                        ),
                    },
                    showlegend=False,
                )

                st.plotly_chart(
                    comparison_figure,
                    use_container_width=True,
                    key=(
                        f"spacing_comparison_"
                        f"{structure}_{length_unit}"
                    ),
                    config={
                        "displaylogo": False,
                    },
                )

        except ValueError as error:
            st.error(
                f"Calculation error: {error}"
            )


elif calculator == "Bragg Law":
    st.header("Bragg Law")

    st.write(
        "Calculate theoretical diffraction angles using wavelength, "
        "interplanar spacing and diffraction order."
    )

    input_column, explanation_column = st.columns(
        [0.95, 1.05],
        gap="large",
    )

    with input_column:
        st.subheader("Calculator Inputs")

        radiation_name = st.selectbox(
            "X-ray radiation",
            list(X_RAY_WAVELENGTH_PRESETS),
            key="bragg_radiation",
        )

        wavelength_unit = st.selectbox(
            "Wavelength unit",
            ["Å", "pm", "nm"],
            key="bragg_wavelength_unit",
        )

        preset_wavelength = X_RAY_WAVELENGTH_PRESETS[
            radiation_name
        ]

        if preset_wavelength is None:
            wavelength_default = convert_length_from_angstrom(
                value=1.5406,
                unit=wavelength_unit,
            )
        else:
            wavelength_default = convert_length_from_angstrom(
                value=preset_wavelength,
                unit=wavelength_unit,
            )

        wavelength = st.number_input(
            "X-ray wavelength",
            min_value=0.000001,
            value=float(wavelength_default),
            step=0.01,
            format="%.6f",
            key=(
                f"bragg_wavelength_{radiation_name}_"
                f"{wavelength_unit}"
            ),
            disabled=(preset_wavelength is not None),
        )

        spacing_method = st.radio(
            "d-spacing input method",
            [
                "Enter d-spacing directly",
                "Calculate from lattice parameter and (hkl)",
            ],
            key="bragg_spacing_method",
        )

        spacing_unit = st.selectbox(
            "Spacing unit",
            ["Å", "pm", "nm"],
            key="bragg_spacing_unit",
        )

        if spacing_method == "Enter d-spacing directly":
            d_spacing = st.number_input(
                "Interplanar spacing (d)",
                min_value=0.000001,
                value=2.3380,
                step=0.1,
                format="%.6f",
                key="bragg_d_spacing",
            )

            structure = None
            lattice_parameter = None
            h = k = l = None

        else:
            structure = st.selectbox(
                "Cubic crystal structure",
                ["SC", "BCC", "FCC"],
                key="bragg_structure",
            )

            lattice_parameter = st.number_input(
                "Lattice parameter",
                min_value=0.000001,
                value=4.0495,
                step=0.1,
                format="%.6f",
                key="bragg_lattice_parameter",
            )

            st.markdown("#### Miller Indices")
            h_column, k_column, l_column = st.columns(3)

            with h_column:
                h = st.number_input(
                    "h",
                    value=1,
                    step=1,
                    format="%d",
                    key="bragg_h",
                )

            with k_column:
                k = st.number_input(
                    "k",
                    value=1,
                    step=1,
                    format="%d",
                    key="bragg_k",
                )

            with l_column:
                l = st.number_input(
                    "l",
                    value=1,
                    step=1,
                    format="%d",
                    key="bragg_l",
                )

            d_spacing = None

        diffraction_order = st.number_input(
            "Diffraction order (n)",
            min_value=1,
            value=1,
            step=1,
            format="%d",
            key="bragg_order",
        )

        calculate_bragg_button = st.button(
            "Calculate Diffraction Angle",
            type="primary",
            use_container_width=True,
            key="bragg_button",
        )

    with explanation_column:
        st.subheader("Bragg Diffraction")
        st.latex(r"n\lambda = 2d\sin\theta")

        st.markdown(
            """
- **λ:** X-ray wavelength
- **d:** interplanar spacing
- **n:** diffraction order
- **θ:** Bragg angle
- **2θ:** angle normally shown on an XRD pattern
"""
        )

        st.info(
            "Powder XRD patterns normally use 2θ on the horizontal "
            "axis. This calculator reports both θ and 2θ."
        )

    if calculate_bragg_button:
        try:
            wavelength_angstrom = convert_length_to_angstrom(
                value=wavelength,
                unit=wavelength_unit,
            )

            if spacing_method == "Enter d-spacing directly":
                spacing_angstrom = convert_length_to_angstrom(
                    value=d_spacing,
                    unit=spacing_unit,
                )
                plane_label = "Direct input"
            else:
                lattice_angstrom = convert_length_to_angstrom(
                    value=lattice_parameter,
                    unit=spacing_unit,
                )

                spacing_result = calculate_interplanar_spacing(
                    structure=structure,
                    lattice_parameter=lattice_angstrom,
                    h=h,
                    k=k,
                    l=l,
                )

                spacing_angstrom = (
                    spacing_result.interplanar_spacing
                )
                plane_label = (
                    f"({spacing_result.h}"
                    f"{spacing_result.k}"
                    f"{spacing_result.l})"
                )

            result = calculate_bragg_angle(
                wavelength=wavelength_angstrom,
                interplanar_spacing=spacing_angstrom,
                diffraction_order=diffraction_order,
            )

            spacing_display = convert_length_from_angstrom(
                value=spacing_angstrom,
                unit=spacing_unit,
            )

            scroll_to_results("bragg-results")
            st.success("✓ Calculation completed successfully.")
            st.divider()
            st.header("Results")

            metric_1, metric_2, metric_3, metric_4 = st.columns(4)

            metric_1.metric(
                "Diffraction Angle (2θ)",
                f"{result.two_theta_degrees:.4f}°",
            )
            metric_2.metric(
                "Bragg Angle (θ)",
                f"{result.theta_degrees:.4f}°",
            )
            metric_3.metric(
                f"d-Spacing ({spacing_unit})",
                f"{spacing_display:.6f}",
            )
            metric_4.metric(
                "Diffraction Order",
                str(result.diffraction_order),
            )

            interpretation_tab, steps_tab, order_tab = st.tabs(
                [
                    "Engineering Interpretation",
                    "Step-by-Step Calculation",
                    "Order Comparison",
                ]
            )

            with interpretation_tab:
                st.subheader("Interpretation")
                st.write(
                    f"The predicted peak position is "
                    f"**2θ = {result.two_theta_degrees:.4f}°**."
                )

                if plane_label != "Direct input":
                    st.write(
                        f"The d-spacing was calculated from the "
                        f"**{plane_label}** planes of the selected "
                        f"{structure} lattice."
                    )

                st.write(
                    "For a fixed wavelength, a smaller d-spacing "
                    "moves the peak toward a larger 2θ value."
                )

                st.warning(
                    "Bragg's law predicts geometric peak position. "
                    "It does not determine reflection intensity or "
                    "whether a reflection is allowed by structure rules."
                )

            with steps_tab:
                st.subheader("1. Bragg's Law")
                st.latex(r"n\lambda = 2d\sin\theta")

                st.subheader("2. Rearrangement")
                st.latex(
                    r"\theta=\sin^{-1}\left(\frac{n\lambda}{2d}\right)"
                )

                st.subheader("3. Input Values")
                st.latex(
                    rf"""
                    n={result.diffraction_order},\qquad
                    \lambda={wavelength_angstrom:.6f}\,
                    \mathrm{{\mathring{{A}}}},\qquad
                    d={spacing_angstrom:.6f}\,
                    \mathrm{{\mathring{{A}}}}
                    """
                )

                st.subheader("4. Sine Term")
                st.latex(
                    rf"""
                    \sin\theta=
                    \frac{{{result.diffraction_order}\times
                    {wavelength_angstrom:.6f}}}
                    {{2\times{spacing_angstrom:.6f}}}
                    ={result.sine_theta:.6f}
                    """
                )

                st.subheader("5. Angles")
                st.latex(
                    rf"""
                    \theta={result.theta_degrees:.4f}^\circ,
                    \qquad
                    2\theta={result.two_theta_degrees:.4f}^\circ
                    """
                )

            with order_tab:
                rows = []

                for order in range(1, 6):
                    try:
                        order_result = calculate_bragg_angle(
                            wavelength=wavelength_angstrom,
                            interplanar_spacing=spacing_angstrom,
                            diffraction_order=order,
                        )
                        rows.append(
                            {
                                "Order (n)": order,
                                "θ (degrees)": (
                                    order_result.theta_degrees
                                ),
                                "2θ (degrees)": (
                                    order_result.two_theta_degrees
                                ),
                                "Status": "Possible",
                            }
                        )
                    except ValueError:
                        rows.append(
                            {
                                "Order (n)": order,
                                "θ (degrees)": None,
                                "2θ (degrees)": None,
                                "Status": "Not possible",
                            }
                        )

                order_table = pd.DataFrame(rows)
                st.dataframe(
                    order_table,
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "θ (degrees)": st.column_config.NumberColumn(
                            format="%.4f"
                        ),
                        "2θ (degrees)": st.column_config.NumberColumn(
                            format="%.4f"
                        ),
                    },
                )

                possible = order_table[
                    order_table["Status"] == "Possible"
                ]

                if not possible.empty:
                    figure = go.Figure(
                        go.Bar(
                            x=possible["Order (n)"],
                            y=possible["2θ (degrees)"],
                            text=[
                                f"{value:.2f}°"
                                for value in possible["2θ (degrees)"]
                            ],
                            textposition="outside",
                            hovertemplate=(
                                "<b>Order %{x}</b><br>"
                                "2θ: %{y:.4f}°"
                                "<extra></extra>"
                            ),
                        )
                    )
                    figure.update_layout(
                        height=360,
                        margin={
                            "l": 10,
                            "r": 10,
                            "t": 35,
                            "b": 10,
                        },
                        xaxis={
                            "title": "Diffraction Order",
                            "dtick": 1,
                        },
                        yaxis={
                            "title": "Diffraction Angle, 2θ (°)",
                        },
                        showlegend=False,
                    )
                    st.plotly_chart(
                        figure,
                        use_container_width=True,
                        key="bragg_order_comparison",
                        config={"displaylogo": False},
                    )

        except ValueError as error:
            st.error(f"Calculation error: {error}")


elif calculator == "XRD Peak Calculator":
    st.header("XRD Peak Calculator")
    st.write("Generate a simplified theoretical powder-XRD stick pattern for cubic crystals.")

    input_col, visual_col = st.columns([0.85, 1.15], gap="large")
    with input_col:
        st.subheader("Pattern Inputs")
        xrd_structure = st.selectbox("Crystal structure", ["SC", "BCC", "FCC"], index=2, key="xrd_structure")
        xrd_a = st.number_input("Lattice parameter (Å)", min_value=0.1, value=4.0495, step=0.01, format="%.4f", key="xrd_a")
        radiation = st.selectbox("X-ray radiation", ["Cu Kα — 1.5406 Å", "Co Kα — 1.78897 Å", "Mo Kα — 0.71073 Å", "Custom"], key="xrd_radiation")
        wavelength_map = {"Cu Kα — 1.5406 Å": 1.5406, "Co Kα — 1.78897 Å": 1.78897, "Mo Kα — 0.71073 Å": 0.71073}
        if radiation == "Custom":
            xrd_wavelength = st.number_input("Wavelength (Å)", min_value=0.01, value=1.5406, step=0.01, format="%.5f")
        else:
            xrd_wavelength = wavelength_map[radiation]
        max_index = st.slider("Maximum Miller index", 2, 10, 6)
        angle_range = st.slider("2θ range (°)", 0, 160, (10, 120))
        xrd_button = st.button("Generate XRD Pattern", type="primary", use_container_width=True, key="xrd_button")
        st.markdown('<div class="accent-card"><b>Selection rules</b><br>SC: all reflections<br>BCC: h+k+l even<br>FCC: indices all odd or all even</div>', unsafe_allow_html=True)

    with visual_col:
        st.subheader("Crystal Structure")
        st.plotly_chart(create_structure_figure(xrd_structure), use_container_width=True, key=f"xrd_structure_{xrd_structure}", config={"displaylogo": False, "scrollZoom": True})
        st.caption("The generated pattern is theoretical and uses simplified geometric relative intensities.")

    if xrd_button:
        try:
            peaks = generate_xrd_peaks(
                structure=xrd_structure,
                lattice_parameter=xrd_a,
                wavelength=xrd_wavelength,
                max_miller_index=max_index,
                min_two_theta=angle_range[0],
                max_two_theta=angle_range[1],
            )
            st.markdown('<div id="xrd-results"></div>', unsafe_allow_html=True)
            if not peaks:
                st.warning("No allowed peaks were found in the selected 2θ range.")
            else:
                st.success(f"Pattern generated successfully — {len(peaks)} allowed reflections found.")
                st.header("Theoretical XRD Pattern")
                peak_df = pd.DataFrame({
                    "Plane": [f"({p.h}{p.k}{p.l})" for p in peaks],
                    "2θ (°)": [round(p.two_theta_degrees, 4) for p in peaks],
                    "d-spacing (Å)": [round(p.interplanar_spacing, 5) for p in peaks],
                    "Relative intensity (%)": [round(p.relative_intensity, 2) for p in peaks],
                    "Multiplicity": [p.multiplicity for p in peaks],
                })
                strongest = max(peaks, key=lambda p: p.relative_intensity)
                m1, m2, m3 = st.columns(3)
                m1.metric("Allowed Peaks", len(peaks))
                m2.metric("Strongest Reflection", f"({strongest.h}{strongest.k}{strongest.l})")
                m3.metric("Strongest Peak, 2θ", f"{strongest.two_theta_degrees:.2f}°")

                fig = go.Figure()
                for p in peaks:
                    fig.add_trace(go.Scatter(x=[p.two_theta_degrees, p.two_theta_degrees], y=[0, p.relative_intensity], mode="lines", line={"width": 3}, hovertemplate=f"<b>({p.h}{p.k}{p.l})</b><br>2θ = {p.two_theta_degrees:.3f}°<br>d = {p.interplanar_spacing:.4f} Å<br>I = {p.relative_intensity:.1f}%<extra></extra>", showlegend=False))
                fig.add_trace(go.Scatter(x=[p.two_theta_degrees for p in peaks], y=[p.relative_intensity for p in peaks], mode="markers+text", text=[f"({p.h}{p.k}{p.l})" for p in peaks], textposition="top center", marker={"size": 8}, hoverinfo="skip", showlegend=False))
                fig.update_layout(height=500, margin={"l": 15, "r": 15, "t": 30, "b": 20}, xaxis={"title": "2θ (degrees)", "range": list(angle_range)}, yaxis={"title": "Relative Intensity (%)", "range": [0, 115]}, showlegend=False)
                st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False}, key="xrd_pattern")
                tab1, tab2, tab3 = st.tabs(["Peak Table", "Method", "Engineering Interpretation"])
                with tab1:
                    st.dataframe(peak_df, use_container_width=True, hide_index=True)
                    st.download_button("Download peak table as CSV", peak_df.to_csv(index=False).encode("utf-8"), "theoretical_xrd_peaks.csv", "text/csv", use_container_width=True)
                with tab2:
                    st.latex(r"d_{hkl}=\frac{a}{\sqrt{h^2+k^2+l^2}}")
                    st.latex(r"2\theta=2\sin^{-1}\left(\frac{\lambda}{2d_{hkl}}\right)")
                    st.write("Reflections are filtered using the SC, BCC or FCC lattice selection rule. Relative intensity is a simplified multiplicity and Lorentz–polarization estimate; it is not a full structure-factor simulation.")
                with tab3:
                    st.write("Peak positions are controlled mainly by lattice parameter, wavelength and plane spacing. A larger lattice parameter shifts corresponding peaks toward lower 2θ, while a shorter wavelength shifts them toward lower angles for the same planes.")
                    st.info("For experimental phase identification, compare measured data with validated crystallographic databases rather than treating this simplified pattern as a database match.")
                components.html("""<script>const t=window.parent.document.getElementById('xrd-results');if(t){t.scrollIntoView({behavior:'smooth',block:'start'});}</script>""", height=0)
        except ValueError as error:
            st.error(f"Calculation error: {error}")


elif calculator == "Coordination Number":
    st.header("Coordination Number")
    st.write("Explore the first coordination shell and nearest-neighbour geometry of ideal crystal structures.")

    input_col, model_col = st.columns([0.85, 1.15], gap="large")
    with input_col:
        st.subheader("Structure Inputs")
        cn_structure = st.selectbox("Crystal structure", ["SC", "BCC", "FCC", "HCP"], index=2, key="cn_structure")
        cn_radius = st.number_input("Atomic radius", min_value=0.001, value=1.25, step=0.05, format="%.4f", key="cn_radius")
        cn_unit = st.selectbox("Radius unit", ["Å", "pm", "nm"], key="cn_unit")
        cn_button = st.button("Calculate Coordination", type="primary", use_container_width=True, key="cn_button")
        show_structure_card(cn_structure)
    with model_col:
        st.subheader("Neighbourhood Model")
        st.plotly_chart(create_structure_figure(cn_structure), use_container_width=True, key=f"cn_model_{cn_structure}", config={"displaylogo": False, "scrollZoom": True})
        st.caption("Rotate and zoom the idealized structure to inspect its atomic arrangement.")

    st.divider()
    st.subheader("Reference Comparison")
    cn_reference = pd.DataFrame({
        "Structure": ["SC", "BCC", "FCC", "HCP"],
        "Coordination number": [6, 8, 12, 12],
        "First-shell geometry": ["Octahedral directions", "Cube-corner directions", "Cuboctahedral shell", "Close-packed shell"],
        "Packing efficiency": ["52.36%", "68.02%", "74.05%", "74.05%"],
    })
    st.dataframe(cn_reference, use_container_width=True, hide_index=True)

    if cn_button:
        try:
            radius_a = convert_length_to_angstrom(cn_radius, cn_unit)
            result = calculate_coordination_number(cn_structure, radius_a)
            neighbor_distance = convert_length_from_angstrom(result.nearest_neighbor_distance, cn_unit)
            st.markdown('<div id="cn-results"></div>', unsafe_allow_html=True)
            st.success("Coordination analysis completed successfully.")
            st.header("Results")
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Coordination Number", result.coordination_number)
            c2.metric("Nearest-Neighbour Distance", f"{neighbor_distance:.4f} {cn_unit}")
            c3.metric("Atoms per Unit Cell", f"{result.atoms_per_unit_cell:g}")
            c4.metric("First Coordination Shell", f"{result.coordination_number} atoms")
            interpretation, steps = st.tabs(["Engineering Interpretation", "Calculation Basis"])
            with interpretation:
                descriptions = {
                    "SC": "Each atom has six nearest neighbours along the ±x, ±y and ±z directions. The open arrangement gives the lowest coordination and packing efficiency among the listed structures.",
                    "BCC": "Each atom has eight nearest neighbours positioned toward the corners of a cube. BCC is more efficiently coordinated than SC but is not close packed.",
                    "FCC": "Each atom has twelve nearest neighbours in a cuboctahedral first shell. This is a close-packed environment with high packing efficiency.",
                    "HCP": "Each atom has twelve nearest neighbours: six in its own basal plane, three above and three below. It is close packed like FCC but has a different stacking sequence.",
                }
                st.write(descriptions[result.structure])
                st.write("Coordination number influences local bonding environment, deformation mechanisms, diffusion pathways and the stability of crystal structures.")
            with steps:
                st.latex(r"d_{nn}=2r")
                st.latex(rf"d_{{nn}}=2({cn_radius:.4f})={neighbor_distance:.4f}\,\mathrm{{{cn_unit}}}")
                st.write("For the ideal hard-sphere models used here, contacting nearest-neighbour atoms are separated by two atomic radii.")
            components.html("""<script>const t=window.parent.document.getElementById('cn-results');if(t){t.scrollIntoView({behavior:'smooth',block:'start'});}</script>""", height=0)
        except ValueError as error:
            st.error(f"Calculation error: {error}")


st.markdown(
    """
<div class="footer-note">
    Crystal Calculator Suite · Materials Science Portfolio Project
</div>
""",
    unsafe_allow_html=True,
)