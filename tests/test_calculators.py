import math

import pytest

from src.calculators import (
    calculate_bragg_angle,
    calculate_coordination_number,
    generate_xrd_peaks,
    is_reflection_allowed,
    calculate_interplanar_spacing,
)


def test_111_spacing_for_cubic_cell():
    result = calculate_interplanar_spacing(
        structure="FCC",
        lattice_parameter=4.0,
        h=1,
        k=1,
        l=1,
    )
    assert result.interplanar_spacing == pytest.approx(
        4.0 / math.sqrt(3)
    )


def test_zero_miller_indices_are_rejected():
    with pytest.raises(ValueError, match="cannot all be zero"):
        calculate_interplanar_spacing(
            structure="SC",
            lattice_parameter=4.0,
            h=0,
            k=0,
            l=0,
        )


def test_bragg_angle_for_aluminium_111_cu_ka():
    result = calculate_bragg_angle(
        wavelength=1.5406,
        interplanar_spacing=4.0495 / math.sqrt(3),
        diffraction_order=1,
    )
    assert result.two_theta_degrees == pytest.approx(
        38.47, abs=0.05
    )


def test_impossible_bragg_reflection_is_rejected():
    with pytest.raises(ValueError, match="No Bragg reflection"):
        calculate_bragg_angle(
            wavelength=2.0,
            interplanar_spacing=0.5,
            diffraction_order=1,
        )


def test_nonpositive_diffraction_order_is_rejected():
    with pytest.raises(ValueError, match="positive integer"):
        calculate_bragg_angle(
            wavelength=1.5406,
            interplanar_spacing=2.0,
            diffraction_order=0,
        )


def test_xrd_selection_rules():
    assert is_reflection_allowed("SC", 1, 0, 0)
    assert not is_reflection_allowed("BCC", 1, 0, 0)
    assert is_reflection_allowed("BCC", 1, 1, 0)
    assert is_reflection_allowed("FCC", 1, 1, 1)
    assert not is_reflection_allowed("FCC", 1, 1, 0)


def test_generate_fcc_xrd_peaks():
    peaks = generate_xrd_peaks("FCC", 4.0495, 1.5406, 6, 10, 120)
    assert peaks
    assert (peaks[0].h, peaks[0].k, peaks[0].l) == (1, 1, 1)
    assert peaks[0].two_theta_degrees == pytest.approx(38.47, abs=0.15)


def test_coordination_number():
    result = calculate_coordination_number("FCC", 1.25)
    assert result.coordination_number == 12
    assert result.nearest_neighbor_distance == pytest.approx(2.5)