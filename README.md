Crystal Calculator Suite

A Python and Streamlit application for crystallography and materials science calculations. The project combines engineering formulas, interactive visualizations, theoretical XRD analysis, validation rules, and automated tests in a single browser-based interface.

Overview

Crystal Calculator Suite is designed as an educational and engineering toolkit for working with common crystal structures. It supports Simple Cubic, Body-Centered Cubic, Face-Centered Cubic, and Hexagonal Close-Packed structures across several calculation modules.

The application focuses on clear results, step-by-step derivations, engineering interpretation, interactive Plotly charts, and input validation.

Features

Atomic Packing Factor Calculator

Calculates lattice parameter from atomic radius

Calculates unit-cell volume

Calculates total atomic volume

Calculates atomic packing factor

Reports packing efficiency and void fraction

Compares the calculated value with the theoretical APF

Supports SC, BCC, FCC, and HCP structures

Theoretical Density Calculator

Calculates theoretical density from crystal structure, atomic weight, and lattice parameter

Supports material presets and custom values

Displays unit-cell mass and volume

Includes unit conversions and calculation steps

Interplanar Spacing Calculator

Calculates cubic interplanar spacing for a selected ((hkl)) plane

Supports SC, BCC, and FCC structures

Validates Miller indices and lattice parameters

Compares common crystallographic planes

Explains the relationship between plane indices and spacing

Bragg Law Calculator

Calculates Bragg angle (\theta) and diffraction angle (2\theta)

Supports common X-ray sources and custom wavelengths

Accepts a direct d-spacing value or calculates it from lattice parameter and Miller indices

Supports different diffraction orders

Rejects physically impossible reflections

XRD Peak Calculator

Generates theoretical XRD peak positions

Applies SC, BCC, and FCC reflection selection rules

Calculates (d_{hkl}), (\theta), and (2\theta)

Produces a theoretical stick-pattern chart

Displays multiplicity and simplified relative intensity

Exports peak data as CSV

Coordination Number Calculator

Reports coordination number for SC, BCC, FCC, and HCP structures

Calculates nearest-neighbour distance

Compares structural packing characteristics

Provides engineering interpretation

Crystal Structures

Structure

Full name

Atoms per unit cell

Coordination number

Ideal APF

SC

Simple Cubic

1

6

0.524

BCC

Body-Centered Cubic

2

8

0.680

FCC

Face-Centered Cubic

4

12

0.740

HCP

Hexagonal Close-Packed

6

12

0.740

XRD Reflection Rules

The theoretical XRD module uses the following structure-dependent rules:

SC: all integer reflections are allowed except ((000))

BCC: (h+k+l) must be even

FCC: (h), (k), and (l) must be either all odd or all even

Main Equations

Interplanar spacing for cubic structures

[d_{hkl}=\frac{a}{\sqrt{h^2+k^2+l^2}}]

Bragg's law

[n\lambda=2d\sin\theta]

Theoretical density

[\rho=\frac{nA}{V_cN_A}]

Atomic packing factor

[APF=\frac{\text{volume occupied by atoms in a unit cell}}{\text{unit-cell volume}}]

Technology Stack

Python

Streamlit

Plotly

Pandas

Pytest

Project Structure

crystal-calculator-suite/
├── app.py
├── requirements.txt
├── README.md
├── src/
│   ├── __init__.py
│   └── calculators.py
└── tests/
    ├── __init__.py
    └── test_calculators.py

Installation

Clone the repository:

git clone https://github.com/tugce-aydin/crystal-calculator-suite.git
cd crystal-calculator-suite

Create and activate a virtual environment:

python3 -m venv .venv
source .venv/bin/activate

On Windows:

.venv\Scripts\activate

Install the dependencies:

pip install -r requirements.txt

Run the Application

streamlit run app.py

Streamlit will display the local application address in the terminal, usually:

http://localhost:8501

Run the Tests

python -m pytest -q

The test suite covers interplanar spacing, Bragg-law validation, XRD reflection rules, theoretical peak generation, and coordination-number calculations.

Example Calculation

For FCC aluminium with:

Lattice parameter: 4.0495 Å

Plane: ((111))

Radiation: Cu Kα, (\lambda=1.5406) Å

Diffraction order: (n=1)

The application gives approximately:

d(111) = 2.338 Å
2θ = 38.47°

Scope and Limitations

Cubic interplanar-spacing calculations currently support SC, BCC, and FCC structures.

The XRD pattern is theoretical and intended for education, comparison, and preliminary analysis.

Relative intensities are simplified and do not replace full structure-factor calculations or experimental phase-identification software.

Experimental effects such as preferred orientation, instrumental broadening, absorption, and background are not modelled.

Author

Ayşe Tuğçe AydınMaterials Science & Technologies student

License

This project is currently provided for educational and portfolio purposes. A formal open-source license can be added later if redistribution or external contributions are planned.