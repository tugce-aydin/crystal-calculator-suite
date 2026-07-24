# Crystal Calculator Suite

Engineering toolkit for crystallography and materials science.

---

## Features

- Atomic Packing Factor (APF)
- Theoretical Density
- Interplanar Spacing
- Bragg Law
- XRD Peak Calculator
- Coordination Number

---

## Technologies

- Python
- Streamlit
- Plotly
- Pandas
- NumPy

---

## Installation

```bash
git clone https://github.com/tugce-aydin/crystal-calculator-suite.git
cd crystal-calculator-suite

pip install -r requirements.txt

streamlit run app.py
```

---

## Running Tests

```bash
pytest
```

---

## Project Structure

```text
crystal-calculator-suite/
│
├── app.py
├── requirements.txt
├── README.md
├── src/
│   └── calculators.py
└── tests/
    └── test_calculators.py
```

---

## Modules

### Atomic Packing Factor
Calculates APF for SC, BCC, FCC and HCP crystal structures.

### Theoretical Density
Computes theoretical density using lattice parameter, atomic mass and crystal structure.

### Interplanar Spacing
Calculates d-spacing from Miller indices.

### Bragg Law
Computes diffraction angle (θ and 2θ) using Bragg's Law.

### XRD Peak Calculator
Generates theoretical XRD peak positions with reflection selection rules.

### Coordination Number
Displays coordination number and nearest-neighbor information for common crystal structures.

---

## Future Improvements

- Hexagonal interplanar spacing
- Experimental XRD pattern comparison
- CIF file support
- Additional crystal structures

---

## License

MIT License