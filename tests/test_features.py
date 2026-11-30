"""Analytical descriptor checks independent of scikit-image's graycoprops."""

import numpy as np
import pytest

from glcm_texture.features import (
    FEATURE_COLUMNS, asm, contrast, correlation, entropy, extract_glcm_features,
    feature_column_names, flatten_glcm_features, idm, texture_features, variance,
)

FUNCTIONS = (asm, contrast, correlation, variance, idm, entropy)
KNOWN = (
    ([[.25, .25], [.25, .25]], [.25, .5, 0, .25, .75, 2]),
    ([[.5, 0], [0, .5]], [.5, 0, 1, .25, 1, 1]),
    ([[0, .5], [.5, 0]], [.5, 1, -1, .25, .5, 1]),
)


@pytest.mark.parametrize("matrix,expected", KNOWN)
@pytest.mark.parametrize("index,function", list(enumerate(FUNCTIONS)))
def test_each_formula_on_uniform_diagonal_and_antidiagonal_matrices(matrix, expected, index, function):
    assert function(matrix) == pytest.approx(expected[index], abs=1e-14)


def test_uniform_16_level_matrix_has_analytical_moments_and_eight_bit_entropy():
    p = np.full((16, 16), 1 / 256)
    # Each offset k occurs on 16-k cells above/below the diagonal.
    expected_idm = (16 + 2 * sum((16-k) / (1+k*k) for k in range(1, 16))) / 256
    np.testing.assert_allclose(texture_features(p), [1/256, 42.5, 0, 21.25, expected_idm, 8])


def test_row_variance_is_not_column_variance_for_asymmetric_matrices():
    p = np.array([[.5, .5], [0, 0]])
    assert variance(p) == 0
    assert variance(p.T) == .25
    assert correlation(p) == correlation(p.T) == 0


def test_constant_nonzero_level_has_zero_correlation_and_entropy():
    p = np.zeros((16, 16))
    p[15, 15] = 1
    with np.errstate(divide="raise", invalid="raise"):
        np.testing.assert_array_equal(texture_features(p), [1, 0, 0, 0, 1, 0])


def test_tiny_positive_variance_is_not_mistaken_for_zero():
    p = np.diag([1.0, 1e-250])
    assert correlation(p) == pytest.approx(1)
    assert variance(p) > 0
    assert np.isfinite(texture_features(p)).all()


def test_existing_4x4_demo_distribution_matches_hand_computation():
    p = np.zeros((16, 16))
    p[:2, :2] = [[1/3, 1/6], [1/6, 1/3]]
    np.testing.assert_allclose(texture_features(p), [5/18, 1/3, 1/3, .25, 5/6, np.log2(3)+1/3])
    assert asm(p) != pytest.approx(np.sqrt(5/18))  # ASM is not energy.


@pytest.mark.parametrize("matrix,error", [
    (None, TypeError), ([[True]], TypeError), ([["1"]], TypeError),
    ([[1+0j]], TypeError), ([], ValueError), ([1], ValueError),
    (np.zeros((2, 3)), ValueError), (np.zeros((2, 2, 1)), ValueError),
    ([[np.nan]], ValueError), ([[np.inf]], ValueError),
    ([[-.1, .6], [.5, 0]], ValueError), ([[1.1]], ValueError),
    (np.zeros((2, 2)), ValueError), (np.ones((2, 2)), ValueError),
    ([[.5, .500001], [0, 0]], ValueError),
])
def test_invalid_nonfinite_or_unnormalized_probability_matrices_are_rejected(matrix, error):
    with pytest.raises(error):
        texture_features(matrix)


def test_normalization_tolerance_does_not_silently_renormalize():
    p = np.array([[.5, .500000005], [0, 0]])
    assert asm(p) == float(np.sum(p*p))
    assert correlation(p) == 0


def stack_with_distinct_offsets():
    matrices = np.zeros((16, 16, 3, 4))
    for d in range(3):
        for a in range(4):
            matrices[d, a+4, d, a] = 1
    return matrices


def test_tensor_vector_and_column_order_follow_distance_angle_descriptor_contract():
    matrices = stack_with_distinct_offsets()
    before = matrices.copy()
    tensor = extract_glcm_features(matrices)
    vector = flatten_glcm_features(matrices)
    assert tensor.shape == (3, 4, 6) and vector.shape == (72,)
    assert tensor.dtype == vector.dtype == np.float64
    expected = []
    for d in range(3):
        for a in range(4):
            squared_difference = (d-a-4)**2
            values = [1, squared_difference, 0, 0, 1/(1+squared_difference), 0]
            np.testing.assert_allclose(tensor[d, a], values)
            expected.extend(values)
    np.testing.assert_allclose(vector, expected)
    assert np.isfinite(vector).all()
    np.testing.assert_array_equal(matrices, before)
    np.testing.assert_array_equal(vector, flatten_glcm_features(matrices.copy()))
    assert FEATURE_COLUMNS == feature_column_names()
    assert len(FEATURE_COLUMNS) == len(set(FEATURE_COLUMNS)) == 72
    assert FEATURE_COLUMNS[:6] == (
        "asm_d1_a0", "contrast_d1_a0", "correlation_d1_a0", "variance_d1_a0", "idm_d1_a0", "entropy_d1_a0",
    )
    assert FEATURE_COLUMNS[6] == "asm_d1_a45"
    assert FEATURE_COLUMNS[24] == "asm_d2_a0"
    assert FEATURE_COLUMNS[66] == "asm_d3_a135"
    assert FEATURE_COLUMNS[-1] == "entropy_d3_a135"


@pytest.mark.parametrize("shape", [(16, 16), (2, 2, 3, 4), (16, 16, 3, 3)])
def test_stack_shape_validation(shape):
    with pytest.raises(ValueError, match="shape"):
        extract_glcm_features(np.zeros(shape))


@pytest.mark.parametrize("bad", [np.nan, np.inf, -.1, 2.0])
def test_stack_value_validation(bad):
    matrices = stack_with_distinct_offsets()
    matrices[0, 0, 0, 0] = bad
    with pytest.raises(ValueError):
        extract_glcm_features(matrices)


def test_one_unnormalized_slice_invalidates_whole_stack():
    matrices = stack_with_distinct_offsets()
    matrices[:, :, 2, 3] *= .9
    with pytest.raises(ValueError, match="normalized"):
        extract_glcm_features(matrices)
