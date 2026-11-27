# GLCM Texture Classification

GLCM Texture Classification is a planned Python project for classifying material textures using Gray-Level Co-occurrence Matrices (GLCMs), Haralick texture descriptors, and supervised machine learning.

The repository currently contains project documentation, a `.gitignore`, and a `LICENSE`. Image processing, feature extraction, model training, evaluation, and the user interface are **not yet implemented**. No dataset has been selected or downloaded, and no experimental results are available.

## Problem Statement and Motivation

Materials can differ in surface roughness, regularity, granularity, and directional structure. These visual properties can be difficult to represent using individual pixel intensities or global intensity statistics alone.

GLCM descriptors summarize spatial relationships between neighboring gray levels. The proposed approach will investigate whether these interpretable texture statistics can distinguish material categories under a reproducible experimental protocol. Potential challenges include illumination changes, image scale, surface orientation, and variation within each material category.

## Project Objectives

The planned objectives are to:

- Define a reproducible preprocessing and texture-feature extraction workflow.
- Compute GLCMs for multiple distances and orientations.
- Extract six specified Haralick texture descriptors.
- Train and compare supervised classification baselines for material textures.
- Evaluate predictive performance using held-out data and class-level metrics.
- Explore the influence of quantization and GLCM configuration on performance.
- Provide a Streamlit interface for inspecting images, features, and predictions after the core pipeline is validated.

These objectives describe future work; none represents a completed implementation.

## Scientific Background: Gray-Level Co-occurrence Matrix

A Gray-Level Co-occurrence Matrix counts how often two gray levels occur at a specified spatial offset in an image. For a grayscale image quantized into `L` levels, a GLCM has shape `L x L`. Entry `C(i, j; d, theta)` counts valid pixel pairs whose reference pixel has level `i` and whose neighboring pixel, at distance `d` and orientation `theta`, has level `j`.

Normalizing the counts gives a joint probability distribution:

```text
P(i, j) = C(i, j) / sum_i sum_j C(i, j)
```

Each nonempty normalized matrix sums to one. Different offsets capture different spatial relationships, so a texture generally requires several GLCMs rather than a single matrix.

The implementation will explicitly document gray-level quantization, offset conventions, boundary handling, matrix symmetry, and normalization. Quantization reduces matrix size and may affect texture sensitivity. Symmetric matrices combine counts for both directions of a pixel pair; this option remains to be assessed.

## Haralick Texture Features

The planned feature set comprises the following six descriptors. In the definitions below, `P(i, j)` is a normalized GLCM, indices range from `0` to `L - 1`, and each double sum covers all `(i, j)` entries.

```text
px(i) = sum_j P(i, j)              py(j) = sum_i P(i, j)
mu_x = sum_i i * px(i)            mu_y = sum_j j * py(j)
sigma_x^2 = sum_i (i - mu_x)^2 * px(i)
sigma_y^2 = sum_j (j - mu_y)^2 * py(j)
```

### Angular Second Moment (ASM)

```text
ASM = sum_i sum_j P(i, j)^2
```

ASM measures concentration of co-occurrence probabilities. Higher values indicate a distribution concentrated in fewer entries. ASM will be distinguished from energy, which is commonly defined as the square root of ASM.

### Contrast

```text
Contrast = sum_i sum_j (i - j)^2 * P(i, j)
```

Contrast measures gray-level differences between paired pixels, with larger differences receiving greater weight.

### Correlation

```text
Correlation = sum_i sum_j (i - mu_x) * (j - mu_y) * P(i, j)
              / (sigma_x * sigma_y)
```

Correlation measures the linear dependence of paired gray levels. The formula is undefined if either marginal standard deviation is zero. A consistent handling policy for these cases will be specified and tested before training.

### Variance

```text
Variance = sum_i sum_j (i - mu_x)^2 * P(i, j)
```

This project plans to use the row-marginal variance convention, measuring gray-level dispersion around `mu_x`. Because Haralick variance conventions differ, the chosen definition will be kept explicit in the implementation and experiment configuration.

### Inverse Difference Moment (IDM)

```text
IDM = sum_i sum_j P(i, j) / (1 + (i - j)^2)
```

IDM emphasizes co-occurrences near the main diagonal and describes local gray-level similarity. Related homogeneity measures may use different denominators; the planned implementation will follow the squared-difference definition above.

### Entropy

```text
Entropy = -sum_i sum_j P(i, j) * log2(P(i, j))
```

Entropy measures uncertainty in the co-occurrence distribution. Zero-probability entries contribute zero, and base-2 logarithms express entropy in bits.

## Planned Image-Processing Pipeline

1. **Image loading:** Read images and labels from a future, documented dataset layout; validate file readability and supported formats.
2. **Grayscale conversion:** Convert color inputs to grayscale using a consistent channel-order convention.
3. **Quantization:** Map intensities to a configurable number of gray levels. The level count and any resizing policy remain to be selected through experiments.
4. **GLCM extraction:** Compute normalized co-occurrence matrices for the planned distance and orientation combinations.
5. **Feature extraction:** Compute ASM, Contrast, Correlation, Variance, IDM, and Entropy for each matrix.
6. **Classification:** Train and compare candidate supervised baselines, such as a support vector machine and a random forest. Final estimators and hyperparameters remain undecided.
7. **Evaluation:** Measure held-out performance and inspect class-level errors using a confusion matrix.

Feature scaling, where required by an estimator, will be fitted only on training data. The final feature representation will be defined before model comparison; concatenating the per-configuration features is the initial proposed baseline.

## Planned GLCM Configurations

- **Distances:** `1`, `2`, and `3` pixels.
- **Orientations:** `0`, `45`, `90`, and `135` degrees, corresponding to `0`, `pi/4`, `pi/2`, and `3*pi/4` radians.
- **Configuration count:** Three distances multiplied by four orientations gives 12 matrices per image.
- **Proposed feature vector:** Six descriptors per matrix would produce 72 values per image if concatenated without aggregation.

Distances and angles will be interpreted using the selected library's integer pixel-offset convention. Diagonal offsets involve discretization, so the actual offsets will be documented and verified. Orientation pooling or other aggregation strategies may be compared later; rotational invariance is not assumed.

## Proposed Application: Material Texture Classification

The intended application is assigning a material category to an image of a surface based on its texture. Illustrative categories include wood, fabric, stone, and metal; these are examples of possible application classes, not a selected dataset or established label set.

A suitable dataset, its license, class definitions, acquisition conditions, and sample counts must be established before experiments begin. Any future performance claims will be limited to the evaluated data and experimental conditions.

## Planned Technology Stack

- **Python:** Core implementation and experiment orchestration.
- **NumPy:** Numerical arrays and feature calculations.
- **OpenCV:** Image loading and preprocessing.
- **scikit-image:** GLCM computation and supported texture properties.
- **scikit-learn:** Classification, preprocessing pipelines, model selection, and evaluation.
- **Matplotlib:** Visualizations of images, texture features, and evaluation outputs.
- **Streamlit:** A future interactive demonstration interface.

Dependency versions and installation instructions will be added when the initial executable implementation exists. No dependency manifest or runnable application is provided at this stage.

## Planned Evaluation Methodology

The proposed evaluation will use a reproducible training and held-out test split, with stratification where feasible. If several images or crops originate from the same physical sample or source image, related observations will stay within the same split to reduce data leakage.

Model selection and hyperparameter tuning will use training data with an appropriate cross-validation strategy. Learned preprocessing will be fitted within each training fold. The test set will remain separate from tuning and will be used for the final evaluation.

Planned metrics are:

- **Accuracy:** Overall fraction of correct predictions.
- **Precision:** Per-class fraction of predicted positives that are correct.
- **Recall:** Per-class fraction of actual positives that are identified.
- **F1-score:** Harmonic mean of precision and recall.
- **Confusion matrix:** Counts of predicted versus actual classes to reveal recurring errors.

Reports will include per-class precision, recall, F1-score, and support, together with macro and weighted averages. The zero-division policy will be stated. Experimental records will include split logic, random seeds, preprocessing settings, GLCM settings, feature definitions, and model parameters. No scores are currently available.

## Project Roadmap

- [x] Establish the initial repository documentation and planned scientific scope.
- [ ] Define dataset selection criteria, licensing requirements, and sample-grouping rules.
- [ ] Establish the Python project structure and dependency specifications.
- [ ] Implement image loading, grayscale conversion, and quantization.
- [ ] Implement configurable GLCM extraction and verify offset conventions.
- [ ] Implement and validate all six descriptors using small, analytically checkable examples.
- [ ] Define reproducible data splits and feature representations.
- [ ] Train and compare baseline classifiers using training-only model selection.
- [ ] Evaluate the selected pipeline on held-out data and document limitations.
- [ ] Build the Streamlit demonstration after validating the core pipeline.

## Project Status

**Stage: initial documentation and design.**

The repository provides this README, `.gitignore`, and `LICENSE`. The processing pipeline, texture descriptors, classification models, evaluation scripts, and Streamlit interface remain planned. No dataset has been downloaded, no dependencies have been installed as part of this initialization, and no experiments have been performed.

The next proposed implementation phase is a minimal preprocessing and configurable GLCM extraction module, with validation on small synthetic arrays before classifier development.

## License

See [LICENSE](LICENSE) for the repository's license terms.
