"""Graphiques scientifiques calculés à partir de données réelles ou importées."""

import matplotlib.pyplot as plt
import numpy as np

from streamlit_app.config import BLUE, NAVY

plt.rcParams.update({"figure.facecolor": "#F8F5EF", "axes.facecolor": "#F8F5EF",
    "text.color": NAVY, "axes.labelcolor": NAVY, "xtick.color": NAVY, "ytick.color": NAVY,
    "axes.spines.top": False, "axes.spines.right": False, "font.size": 11, "figure.dpi": 160})


def image_plot(values, title, *, quantized=False):
    fig, ax = plt.subplots(figsize=(4.4, 3.3), layout="constrained")
    if values.ndim == 3:
        ax.imshow(values, interpolation="nearest")
    else:
        maximum = 15 if quantized else 255
        im = ax.imshow(values, cmap="gray", vmin=0, vmax=maximum, interpolation="nearest")
        fig.colorbar(im, ax=ax, label="Niveau quantifié" if quantized else "Intensité", shrink=.75)
    ax.set_title(title, fontsize=12)
    ax.set_xlabel("Colonne")
    ax.set_ylabel("Ligne")
    return fig


def histogram(values, title, *, quantized=False):
    fig, ax = plt.subplots(figsize=(6.5, 2.5), layout="constrained")
    if values.ndim == 3:
        for i, color, label in ((0, "#B54747", "Rouge"), (1, "#2F7E65", "Vert"), (2, "#175CD3", "Bleu")):
            counts = np.bincount(values[:, :, i].ravel(), minlength=256)
            ax.plot(range(256), counts, color=color, label=label, linewidth=1)
        ax.legend(fontsize=8)
    else:
        count = 16 if quantized else 256
        ax.bar(range(count), np.bincount(values.ravel(), minlength=count), color=BLUE, width=.85)
    ax.set(xlabel="Niveau", ylabel="Pixels", title=title)
    ax.set_ylim(bottom=0)
    return fig


def heatmap(matrix, title, *, maximum=None, annotate=False):
    fig, ax = plt.subplots(figsize=(5.6, 4.7), layout="constrained")
    im = ax.imshow(matrix, cmap="Purples", vmin=0, vmax=maximum, interpolation="nearest")
    ax.set_xticks(range(len(matrix)))
    ax.set_yticks(range(len(matrix)))
    ax.tick_params(labelsize=8)
    ax.set(xlabel="Niveau voisin j", ylabel="Niveau de référence i", title=title)
    fig.colorbar(im, ax=ax, shrink=.8, label="Valeur")
    if annotate:
        for i, j in np.ndindex(matrix.shape):
            if matrix[i, j] > 0:
                ax.text(j, i, f"{matrix[i,j]:.2f}", ha="center", va="center", fontsize=5)
    return fig


def confusion(record, title):
    matrix = np.asarray(record["confusion_matrix"])
    fig, ax = plt.subplots(figsize=(7.5, 5.4), layout="constrained")
    maximum = max(matrix.sum(axis=1))
    im = ax.imshow(matrix, cmap="Purples", vmin=0, vmax=maximum, interpolation="nearest")
    ax.set_xticks(range(len(matrix)), record["classes"], rotation=35, ha="right")
    ax.set_yticks(range(len(matrix)), record["classes"])
    ax.set(xlabel="Classe prédite", ylabel="Classe réelle", title=title)
    for i, j in np.ndindex(matrix.shape):
        ax.text(j, i, str(matrix[i, j]), ha="center", va="center", fontsize=9,
                color="white" if matrix[i, j] > maximum/2 else NAVY)
    fig.colorbar(im, ax=ax, label="Effectif")
    return fig


def comparison(records, keys, labels, title):
    fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
    x = np.arange(len(keys))
    width = .75/len(records)
    for i, (name, metrics) in enumerate(records.items()):
        bars = ax.bar(x+(i-(len(records)-1)/2)*width, [metrics[k] for k in keys], width,
                      label=name, color=[BLUE, "#B96C26", "#A897BD", "#7A5AA6"][i],
                      hatch="//" if i % 2 else "", edgecolor="white")
        ax.bar_label(bars, labels=[f"{metrics[k]*100:.1f} %" for k in keys], padding=3, fontsize=9)
    ax.set_xticks(x, labels)
    ax.set(ylim=(0, 1), ylabel="Score (0 à 1)", title=title)
    ax.legend(fontsize=9, loc="upper right")
    return fig


def distribution(table):
    fig, ax = plt.subplots(figsize=(10, 3.3), layout="constrained")
    x = np.arange(len(table))
    for offset, split, name, color in ((-.25, "train", "Train", BLUE), (0, "validation", "Validation", "#B96C26"),
                                      (.25, "test", "Test réservé", "#A897BD")):
        bars = ax.bar(x+offset, table[split], .23, label=name, color=color, edgecolor="white")
        ax.bar_label(bars, padding=2, fontsize=8)
    ax.set_xticks(x, table.index, rotation=15)
    ax.set(ylim=(0, 51), ylabel="Nombre d'images")
    ax.legend(loc="upper center", ncols=3, fontsize=9)
    return fig


def feature_values(labels, values, title):
    fig, ax = plt.subplots(figsize=(10, 2.6), layout="constrained")
    ax.bar(labels, values, color=BLUE)
    ax.axhline(0, color=NAVY, linewidth=.6)
    ax.set(ylabel="Valeur du descripteur", title=title)
    ax.tick_params(axis="x", rotation=30, labelsize=9)
    return fig
