from dataclasses import dataclass
import math


AVOGADRO_CONSTANT = 6.02214076e23

UNIT_TO_ANGSTROM = {
    "Å": 1.0,
    "pm": 0.01,
    "nm": 10.0,
}


STRUCTURE_DATA = {
    "SC": {
        "atoms_per_unit_cell": 1.0,
        "coordination_number": 6,
        "theoretical_apf": math.pi / 6,
    },
    "BCC": {
        "atoms_per_unit_cell": 2.0,
        "coordination_number": 8,
        "theoretical_apf": math.sqrt(3) * math.pi / 8,
    },
    "FCC": {
        "atoms_per_unit_cell": 4.0,
        "coordination_number": 12,
        "theoretical_apf": math.pi / (3 * math.sqrt(2)),
    },
    "HCP": {
        "atoms_per_unit_cell": 6.0,
        "coordination_number": 12,
        "theoretical_apf": math.pi / (3 * math.sqrt(2)),
    },
}


@dataclass(frozen=True)
class APFResult:
    structure: str
    atomic_radius: float
    atoms_per_unit_cell: float
    lattice_parameter: float
    unit_cell_volume: float
    total_atomic_volume: float
    atomic_packing_factor: float
    theoretical_apf: float


@dataclass(frozen=True)
class DensityResult:
    structure: str
    atomic_weight: float
    atoms_per_unit_cell: float
    lattice_parameter: float
    unit_cell_volume_angstrom_cubed: float
    unit_cell_volume_cm_cubed: float
    mass_per_unit_cell_grams: float
    theoretical_density: float


@dataclass(frozen=True)
class InterplanarSpacingResult:
    structure: str
    lattice_parameter: float
    h: int
    k: int
    l: int
    miller_index_squared_sum: int
    interplanar_spacing: float


@dataclass(frozen=True)
class BraggLawResult:
    wavelength: float
    interplanar_spacing: float
    diffraction_order: int
    theta_degrees: float
    two_theta_degrees: float
    sine_theta: float


@dataclass(frozen=True)
class XRDPeakResult:
    h: int
    k: int
    l: int
    interplanar_spacing: float
    two_theta_degrees: float
    relative_intensity: float
    multiplicity: int


@dataclass(frozen=True)
class CoordinationResult:
    structure: str
    coordination_number: int
    nearest_neighbor_distance: float
    atomic_radius: float
    atoms_per_unit_cell: float



def normalize_structure(structure: str) -> str:
    normalized_structure = structure.strip().upper()

    if normalized_structure not in STRUCTURE_DATA:
        supported_structures = ", ".join(STRUCTURE_DATA)

        raise ValueError(
            f"Unsupported crystal structure: {structure}. "
            f"Supported structures: {supported_structures}."
        )

    return normalized_structure



def validate_positive_number(
    value: float,
    name: str,
) -> float:
    numeric_value = float(value)

    if not math.isfinite(numeric_value):
        raise ValueError(f"{name} must be a finite number.")

    if numeric_value <= 0:
        raise ValueError(f"{name} must be greater than zero.")

    return numeric_value



def validate_miller_index(
    value: int,
    name: str,
) -> int:
    numeric_value = float(value)

    if not math.isfinite(numeric_value):
        raise ValueError(f"{name} must be a finite integer.")

    integer_value = int(numeric_value)

    if numeric_value != integer_value:
        raise ValueError(f"{name} must be an integer.")

    return integer_value



def convert_length_to_angstrom(
    value: float,
    unit: str,
) -> float:
    numeric_value = validate_positive_number(
        value=value,
        name="Length",
    )

    if unit not in UNIT_TO_ANGSTROM:
        raise ValueError(
            f"Unsupported length unit: {unit}. "
            "Supported units: Å, pm and nm."
        )

    return numeric_value * UNIT_TO_ANGSTROM[unit]



def convert_length_from_angstrom(
    value: float,
    unit: str,
) -> float:
    numeric_value = validate_positive_number(
        value=value,
        name="Length",
    )

    if unit not in UNIT_TO_ANGSTROM:
        raise ValueError(
            f"Unsupported length unit: {unit}. "
            "Supported units: Å, pm and nm."
        )

    return numeric_value / UNIT_TO_ANGSTROM[unit]



def convert_volume_from_angstrom_cubed(
    value: float,
    unit: str,
) -> float:
    numeric_value = validate_positive_number(
        value=value,
        name="Volume",
    )

    if unit not in UNIT_TO_ANGSTROM:
        raise ValueError(
            f"Unsupported length unit: {unit}. "
            "Supported units: Å, pm and nm."
        )

    conversion_factor = UNIT_TO_ANGSTROM[unit]

    return numeric_value / conversion_factor**3



def calculate_lattice_parameter(
    structure: str,
    atomic_radius: float,
) -> float:
    normalized_structure = normalize_structure(structure)

    radius = validate_positive_number(
        value=atomic_radius,
        name="Atomic radius",
    )

    if normalized_structure == "SC":
        return 2 * radius

    if normalized_structure == "BCC":
        return 4 * radius / math.sqrt(3)

    if normalized_structure == "FCC":
        return 2 * math.sqrt(2) * radius

    if normalized_structure == "HCP":
        return 2 * radius

    raise ValueError(
        f"Unable to calculate lattice parameter for "
        f"{normalized_structure}."
    )



def calculate_unit_cell_volume(
    structure: str,
    lattice_parameter: float,
) -> float:
    normalized_structure = normalize_structure(structure)

    lattice_value = validate_positive_number(
        value=lattice_parameter,
        name="Lattice parameter",
    )

    if normalized_structure in {"SC", "BCC", "FCC"}:
        return lattice_value**3

    if normalized_structure == "HCP":
        ideal_c_to_a_ratio = math.sqrt(8 / 3)
        c_parameter = ideal_c_to_a_ratio * lattice_value

        return (
            3
            * math.sqrt(3)
            / 2
            * lattice_value**2
            * c_parameter
        )

    raise ValueError(
        f"Unable to calculate unit-cell volume for "
        f"{normalized_structure}."
    )



def calculate_apf(
    structure: str,
    atomic_radius: float,
) -> APFResult:
    normalized_structure = normalize_structure(structure)

    radius = validate_positive_number(
        value=atomic_radius,
        name="Atomic radius",
    )

    structure_data = STRUCTURE_DATA[normalized_structure]
    atoms_per_unit_cell = float(
        structure_data["atoms_per_unit_cell"]
    )

    lattice_parameter = calculate_lattice_parameter(
        structure=normalized_structure,
        atomic_radius=radius,
    )

    unit_cell_volume = calculate_unit_cell_volume(
        structure=normalized_structure,
        lattice_parameter=lattice_parameter,
    )

    single_atom_volume = 4 / 3 * math.pi * radius**3

    total_atomic_volume = (
        atoms_per_unit_cell * single_atom_volume
    )

    atomic_packing_factor = (
        total_atomic_volume / unit_cell_volume
    )

    theoretical_apf = float(
        structure_data["theoretical_apf"]
    )

    return APFResult(
        structure=normalized_structure,
        atomic_radius=radius,
        atoms_per_unit_cell=atoms_per_unit_cell,
        lattice_parameter=lattice_parameter,
        unit_cell_volume=unit_cell_volume,
        total_atomic_volume=total_atomic_volume,
        atomic_packing_factor=atomic_packing_factor,
        theoretical_apf=theoretical_apf,
    )



def calculate_theoretical_density(
    structure: str,
    atomic_weight: float,
    lattice_parameter: float,
) -> DensityResult:
    normalized_structure = normalize_structure(structure)

    atomic_weight_value = validate_positive_number(
        value=atomic_weight,
        name="Atomic weight",
    )

    lattice_parameter_value = validate_positive_number(
        value=lattice_parameter,
        name="Lattice parameter",
    )

    structure_data = STRUCTURE_DATA[normalized_structure]

    atoms_per_unit_cell = float(
        structure_data["atoms_per_unit_cell"]
    )

    unit_cell_volume_angstrom_cubed = (
        calculate_unit_cell_volume(
            structure=normalized_structure,
            lattice_parameter=lattice_parameter_value,
        )
    )

    unit_cell_volume_cm_cubed = (
        unit_cell_volume_angstrom_cubed * 1e-24
    )

    mass_per_unit_cell_grams = (
        atoms_per_unit_cell
        * atomic_weight_value
        / AVOGADRO_CONSTANT
    )

    theoretical_density = (
        mass_per_unit_cell_grams
        / unit_cell_volume_cm_cubed
    )

    return DensityResult(
        structure=normalized_structure,
        atomic_weight=atomic_weight_value,
        atoms_per_unit_cell=atoms_per_unit_cell,
        lattice_parameter=lattice_parameter_value,
        unit_cell_volume_angstrom_cubed=(
            unit_cell_volume_angstrom_cubed
        ),
        unit_cell_volume_cm_cubed=(
            unit_cell_volume_cm_cubed
        ),
        mass_per_unit_cell_grams=(
            mass_per_unit_cell_grams
        ),
        theoretical_density=theoretical_density,
    )



def calculate_interplanar_spacing(
    structure: str,
    lattice_parameter: float,
    h: int,
    k: int,
    l: int,
) -> InterplanarSpacingResult:
    normalized_structure = normalize_structure(structure)

    if normalized_structure == "HCP":
        raise ValueError(
            "The current interplanar-spacing calculator supports "
            "cubic structures only: SC, BCC and FCC."
        )

    lattice_parameter_value = validate_positive_number(
        value=lattice_parameter,
        name="Lattice parameter",
    )

    h_value = validate_miller_index(h, "Miller index h")
    k_value = validate_miller_index(k, "Miller index k")
    l_value = validate_miller_index(l, "Miller index l")

    squared_sum = h_value**2 + k_value**2 + l_value**2

    if squared_sum == 0:
        raise ValueError(
            "Miller indices cannot all be zero. "
            "The (000) plane is undefined."
        )

    interplanar_spacing = (
        lattice_parameter_value / math.sqrt(squared_sum)
    )

    return InterplanarSpacingResult(
        structure=normalized_structure,
        lattice_parameter=lattice_parameter_value,
        h=h_value,
        k=k_value,
        l=l_value,
        miller_index_squared_sum=squared_sum,
        interplanar_spacing=interplanar_spacing,
    )


def calculate_bragg_angle(
    wavelength: float,
    interplanar_spacing: float,
    diffraction_order: int = 1,
) -> BraggLawResult:
    wavelength_value = validate_positive_number(
        value=wavelength,
        name="Wavelength",
    )
    spacing_value = validate_positive_number(
        value=interplanar_spacing,
        name="Interplanar spacing",
    )
    order_value = validate_miller_index(
        value=diffraction_order,
        name="Diffraction order",
    )

    if order_value <= 0:
        raise ValueError(
            "Diffraction order must be a positive integer."
        )

    sine_theta = (
        order_value * wavelength_value
        / (2 * spacing_value)
    )

    if sine_theta > 1:
        raise ValueError(
            "No Bragg reflection is possible for these inputs because "
            "nλ / (2d) is greater than 1."
        )

    theta_degrees = math.degrees(math.asin(sine_theta))

    return BraggLawResult(
        wavelength=wavelength_value,
        interplanar_spacing=spacing_value,
        diffraction_order=order_value,
        theta_degrees=theta_degrees,
        two_theta_degrees=2 * theta_degrees,
        sine_theta=sine_theta,
    )



def is_reflection_allowed(
    structure: str,
    h: int,
    k: int,
    l: int,
) -> bool:
    """Return whether a cubic reflection satisfies lattice selection rules."""
    normalized_structure = normalize_structure(structure)
    if normalized_structure == "HCP":
        raise ValueError("XRD selection rules currently support SC, BCC and FCC.")

    h_value = validate_miller_index(h, "Miller index h")
    k_value = validate_miller_index(k, "Miller index k")
    l_value = validate_miller_index(l, "Miller index l")
    if h_value == k_value == l_value == 0:
        return False

    if normalized_structure == "SC":
        return True
    if normalized_structure == "BCC":
        return (h_value + k_value + l_value) % 2 == 0

    parities = {abs(h_value) % 2, abs(k_value) % 2, abs(l_value) % 2}
    return len(parities) == 1


def _cubic_multiplicity(h: int, k: int, l: int) -> int:
    values = [abs(h), abs(k), abs(l)]
    zero_count = values.count(0)
    unique_count = len(set(values))
    if zero_count == 2:
        return 6
    if zero_count == 1:
        return 12 if unique_count == 3 else 12
    if unique_count == 1:
        return 8
    if unique_count == 2:
        return 24
    return 48


def generate_xrd_peaks(
    structure: str,
    lattice_parameter: float,
    wavelength: float,
    max_miller_index: int = 6,
    min_two_theta: float = 10.0,
    max_two_theta: float = 120.0,
) -> list[XRDPeakResult]:
    """Generate a simplified theoretical cubic powder-XRD stick pattern."""
    normalized_structure = normalize_structure(structure)
    if normalized_structure == "HCP":
        raise ValueError("The XRD peak calculator currently supports cubic structures only.")
    a_value = validate_positive_number(lattice_parameter, "Lattice parameter")
    wavelength_value = validate_positive_number(wavelength, "Wavelength")
    max_index = validate_miller_index(max_miller_index, "Maximum Miller index")
    if max_index < 1:
        raise ValueError("Maximum Miller index must be at least 1.")
    min_angle = float(min_two_theta)
    max_angle = float(max_two_theta)
    if not (0 <= min_angle < max_angle <= 180):
        raise ValueError("2θ range must satisfy 0 ≤ minimum < maximum ≤ 180°.")

    grouped: dict[int, tuple[int, int, int]] = {}
    for h in range(max_index + 1):
        for k in range(h + 1):
            for l in range(k + 1):
                if h == k == l == 0:
                    continue
                q = h*h + k*k + l*l
                if q not in grouped and is_reflection_allowed(normalized_structure, h, k, l):
                    grouped[q] = (h, k, l)

    raw = []
    for q, (h, k, l) in sorted(grouped.items()):
        d = a_value / math.sqrt(q)
        argument = wavelength_value / (2*d)
        if argument > 1:
            continue
        two_theta = 2 * math.degrees(math.asin(argument))
        if min_angle <= two_theta <= max_angle:
            multiplicity = _cubic_multiplicity(h, k, l)
            # Simplified geometric intensity: multiplicity weighted by Lorentz-polarization trend.
            theta = math.radians(two_theta / 2)
            denominator = max((math.sin(theta) ** 2) * math.cos(theta), 1e-12)
            lp = (1 + math.cos(2*theta) ** 2) / denominator
            raw.append((h, k, l, d, two_theta, multiplicity, multiplicity * lp))

    if not raw:
        return []
    max_i = max(item[-1] for item in raw)
    return [
        XRDPeakResult(
            h=h, k=k, l=l,
            interplanar_spacing=d,
            two_theta_degrees=two_theta,
            relative_intensity=100 * intensity / max_i,
            multiplicity=multiplicity,
        )
        for h, k, l, d, two_theta, multiplicity, intensity in raw
    ]


def calculate_coordination_number(
    structure: str,
    atomic_radius: float,
) -> CoordinationResult:
    normalized_structure = normalize_structure(structure)
    radius = validate_positive_number(atomic_radius, "Atomic radius")
    data = STRUCTURE_DATA[normalized_structure]
    return CoordinationResult(
        structure=normalized_structure,
        coordination_number=int(data["coordination_number"]),
        nearest_neighbor_distance=2 * radius,
        atomic_radius=radius,
        atoms_per_unit_cell=float(data["atoms_per_unit_cell"]),
    )