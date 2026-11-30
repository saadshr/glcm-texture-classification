"""Analytical tests for image conversion, pair counting and plot rendering."""

import hashlib
import io

import cv2
import matplotlib
import numpy as np
import pytest
from PIL import Image

matplotlib.use("Agg", force=True)
import matplotlib.pyplot as plt

from examples.glcm_demo import main, synthetic_image
from glcm_texture import compute_glcm, load_image, quantize_grayscale, to_grayscale
from glcm_texture.visualization import plot_preprocessing


# Independent integer offsets, written explicitly rather than copied from the
# library's counting implementation. Rows increase downwards.
OFFSETS = (
    ((0, 1), (1, 1), (1, 0), (1, -1)),
    ((0, 2), (1, 1), (2, 0), (1, -1)),
    ((0, 3), (2, 2), (3, 0), (2, -2)),
)


def manual_counts(image, dr, dc):
    result = np.zeros((16, 16), dtype=np.uint32)
    for row, column in np.ndindex(image.shape):
        nr, nc = row + dr, column + dc
        if 0 <= nr < image.shape[0] and 0 <= nc < image.shape[1]:
            result[image[row, column], image[nr, nc]] += 1
    return result


def test_grayscale_known_bgr_colors_and_explicit_rgb():
    bgr = np.array([[[255, 0, 0], [0, 255, 0]],
                    [[0, 0, 255], [255, 255, 255]]], dtype=np.uint8)
    expected = np.array([[29, 150], [76, 255]], dtype=np.uint8)
    before = bgr.copy()
    np.testing.assert_array_equal(to_grayscale(bgr), expected)
    np.testing.assert_array_equal(to_grayscale(bgr[:, :, ::-1], color_order="RGB"), expected)
    np.testing.assert_array_equal(bgr, before)


def test_existing_grayscale_is_copied():
    gray = np.zeros((4, 4), dtype=np.uint8)
    result = to_grayscale(gray)
    assert not np.shares_memory(result, gray)
    np.testing.assert_array_equal(result, gray)


def test_all_256_intensities_are_quantized_into_equal_width_bins():
    original = np.arange(256, dtype=np.uint8).reshape(16, 16)
    before = original.copy()
    quantized = quantize_grayscale(original)
    expected = np.repeat(np.arange(16, dtype=np.uint8), 16).reshape(16, 16)
    np.testing.assert_array_equal(quantized, expected)
    np.testing.assert_array_equal(original, before)
    assert quantized.dtype == np.uint8
    assert quantized.shape == original.shape


@pytest.mark.parametrize("invalid,error", [
    (None, TypeError), (np.zeros((4, 4), dtype=float), TypeError),
    (np.full((4, 4), np.nan), TypeError),
    (np.full((4, 4), -1, dtype=np.int16), TypeError),
    (np.full((4, 4), 256, dtype=np.uint16), TypeError),
    (np.zeros((0, 4), dtype=np.uint8), ValueError),
    (np.zeros((4, 4, 3), dtype=np.uint8), ValueError),
])
def test_quantization_rejects_invalid_inputs(invalid, error):
    with pytest.raises(error):
        quantize_grayscale(invalid)


@pytest.mark.parametrize("image,order,error", [
    (None, "BGR", TypeError),
    (np.zeros((4, 4, 3), dtype=float), "BGR", TypeError),
    (np.zeros((4, 4, 4), dtype=np.uint8), "BGR", ValueError),
    (np.zeros((4, 4, 3), dtype=np.uint8), "HSV", ValueError),
])
def test_grayscale_rejects_invalid_inputs(image, order, error):
    with pytest.raises(error):
        to_grayscale(image, color_order=order)


def test_load_image_preserves_channels_dimensions_and_file_bytes(tmp_path):
    path = tmp_path / "échantillon.png"
    bgr = np.full((4, 5, 3), (255, 32, 16), dtype=np.uint8)
    success, encoded = cv2.imencode(".png", bgr)
    assert success
    path.write_bytes(encoded.tobytes())
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    np.testing.assert_array_equal(load_image(path), bgr)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before


def test_loader_ignores_exif_rotation_to_preserve_native_dimensions(tmp_path):
    path = tmp_path / "oriented.jpg"
    image = Image.new("RGB", (5, 4), (20, 30, 40))
    exif = Image.Exif()
    exif[274] = 6
    image.save(path, exif=exif)
    assert load_image(path).shape == (4, 5, 3)


@pytest.mark.parametrize("content", [b"", b"not an image"])
def test_missing_and_corrupt_files_are_rejected(tmp_path, content):
    with pytest.raises(FileNotFoundError):
        load_image(tmp_path / "missing.png")
    corrupt = tmp_path / "corrupt.jpg"
    corrupt.write_bytes(content)
    with pytest.raises(ValueError, match="decode"):
        load_image(corrupt)


def test_analytical_4x4_example():
    q = quantize_grayscale(to_grayscale(synthetic_image()))
    np.testing.assert_array_equal(q, np.tile([0, 0, 1, 1], (4, 1)))
    directed = compute_glcm(q, symmetric=False, normed=False)
    symmetric = compute_glcm(q, normed=False)
    normalized = compute_glcm(q)
    np.testing.assert_array_equal(directed[:2, :2, 0, 0], [[4, 4], [0, 4]])
    np.testing.assert_array_equal(symmetric[:2, :2, 0, 0], [[8, 4], [4, 8]])
    np.testing.assert_allclose(normalized[:2, :2, 0, 0], [[1/3, 1/6], [1/6, 1/3]])
    assert directed[:, :, 0, 0].sum() == 12
    assert symmetric[:, :, 0, 0].sum() == 24


@pytest.mark.parametrize("distance_index", range(3))
@pytest.mark.parametrize("angle_index", range(4))
@pytest.mark.parametrize("symmetric", [False, True])
@pytest.mark.parametrize("normed", [False, True])
def test_all_glcm_configurations_against_independent_pair_counting(
    distance_index, angle_index, symmetric, normed
):
    q = np.array([[0, 1, 2, 3, 4], [1, 1, 2, 4, 0], [3, 2, 1, 0, 4],
                  [4, 0, 2, 3, 1], [0, 4, 1, 2, 3]], dtype=np.uint8)
    expected = manual_counts(q, *OFFSETS[distance_index][angle_index])
    if symmetric:
        expected = expected + expected.T
    if normed:
        expected = expected / expected.sum()
    actual = compute_glcm(q, symmetric=symmetric, normed=normed)
    assert actual.shape == (16, 16, 3, 4)
    assert actual.dtype == (np.float64 if normed else np.uint32)
    np.testing.assert_allclose(actual[:, :, distance_index, angle_index], expected)


def test_normalization_symmetry_finiteness_and_reproducibility():
    q = (np.arange(64, dtype=np.uint8).reshape(8, 8) // 4)[::2, ::2]
    assert not q.flags.c_contiguous
    before = q.copy()
    first = compute_glcm(q)
    np.testing.assert_array_equal(first, compute_glcm(q.copy()))
    np.testing.assert_allclose(first.sum(axis=(0, 1)), np.ones((3, 4)))
    np.testing.assert_array_equal(first, first.transpose(1, 0, 2, 3))
    np.testing.assert_array_equal(q, before)
    assert np.isfinite(first).all() and (first >= 0).all() and (first <= 1).all()


def test_constant_image_has_one_probability_mass_per_matrix():
    matrices = compute_glcm(np.full((4, 4), 15, dtype=np.uint8))
    np.testing.assert_array_equal(matrices[15, 15], np.ones((3, 4)))
    assert np.count_nonzero(matrices) == 12


@pytest.mark.parametrize("shape", [(3, 4), (4, 3), (1, 1)])
def test_glcm_rejects_images_without_pairs_for_every_offset(shape):
    with pytest.raises(ValueError, match="4 rows"):
        compute_glcm(np.zeros(shape, dtype=np.uint8))


def test_glcm_rejects_unquantized_values_and_invalid_flags():
    with pytest.raises(ValueError, match="0, 15"):
        compute_glcm(np.full((4, 4), 16, dtype=np.uint8))
    with pytest.raises(TypeError, match="bool"):
        compute_glcm(np.zeros((4, 4), dtype=np.uint8), symmetric=1)


def test_four_panel_plot_renders_and_displays_bgr_as_rgb():
    bgr = np.full((4, 4, 3), (255, 0, 0), dtype=np.uint8)
    before = bgr.copy()
    fig = plot_preprocessing(bgr)
    try:
        assert len(fig.axes) == 6  # Four panels plus two colorbars.
        np.testing.assert_array_equal(fig.axes[0].images[0].get_array()[0, 0], [0, 0, 255])
        assert fig.axes[1].images[0].get_clim() == (0, 255)
        assert fig.axes[2].images[0].get_clim() == (0, 15)
        assert fig.axes[3].images[0].get_array().shape == (16, 16)
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png")
        assert buffer.getvalue().startswith(b"\x89PNG\r\n\x1a\n")
        np.testing.assert_array_equal(bgr, before)
    finally:
        plt.close(fig)


def test_visualization_rejects_invalid_selection():
    with pytest.raises(ValueError, match="index"):
        plot_preprocessing(synthetic_image(), distance_index=-1)
    with pytest.raises(TypeError):
        plot_preprocessing(None)


def test_demo_prints_intermediate_results_and_refuses_overwrite(tmp_path, monkeypatch, capsys):
    output = tmp_path / "demo.png"
    monkeypatch.setattr("sys.argv", ["demo", "--no-show", "--output", str(output)])
    main()
    printed = capsys.readouterr().out
    assert "(16, 16, 3, 4)" in printed and "(0, 0), (0, 1), (1, 1)" in printed
    assert output.read_bytes().startswith(b"\x89PNG")
    before = output.read_bytes()
    with pytest.raises(SystemExit):
        main()
    assert output.read_bytes() == before
