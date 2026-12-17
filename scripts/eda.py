"""EDA: saves figures to reports/figures/ and a summary to reports/eda_summary.md.

Usage:
    python scripts/eda.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # headless (works in Codespaces / CI)
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.config import (  # noqa: E402
    BINARY_COLS, CATEGORICAL_COLS, CLEAN_FILE, FIG_DIR, LABELS,
    NUMERIC_COLS, RAW_FILE, ROOT, TARGET,
)
from src.data_prep import load_raw  # noqa: E402

sns.set_theme(style="whitegrid", palette="Set2")
PALETTE = {"no disease": "#4C9F70", "disease": "#D1495B"}


def save(fig, name: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIG_DIR / f"{name}.png", dpi=150)
    plt.close(fig)
    print(f"[fig] {name}.png")


def with_labels(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col, mapping in LABELS.items():
        if col in out:
            out[col] = out[col].map(mapping).fillna(out[col].astype(str))
    return out


def plot_missing(raw: pd.DataFrame) -> None:
    miss = raw.isna().sum()
    fig, ax = plt.subplots(figsize=(8, 3.5))
    miss.plot.bar(ax=ax, color=["#D1495B" if v else "#BBBBBB" for v in miss])
    ax.set(title="Missing values per column (raw)", ylabel="count")
    save(fig, "01_missing_values")


def plot_class_balance(df: pd.DataFrame) -> None:
    lab = with_labels(df)
    counts = lab[TARGET].value_counts()
    fig, ax = plt.subplots(figsize=(5, 4))
    bars = ax.bar(counts.index, counts.values, color=[PALETTE[k] for k in counts.index])
    for b, v in zip(bars, counts.values):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v} ({v / len(df):.0%})", ha="center")
    ax.set(title="Class balance", ylabel="patients")
    save(fig, "02_class_balance")


def plot_numeric_hists(df: pd.DataFrame) -> None:
    lab = with_labels(df)
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    for ax, col in zip(axes.flat, NUMERIC_COLS):
        sns.histplot(lab, x=col, hue=TARGET, kde=True, element="step",
                     palette=PALETTE, ax=ax)
        ax.set_title(col)
    axes.flat[-1].axis("off")
    fig.suptitle("Numeric feature distributions by target", fontsize=14)
    save(fig, "03_numeric_histograms")


def plot_boxplots(df: pd.DataFrame) -> None:
    lab = with_labels(df)
    fig, axes = plt.subplots(1, len(NUMERIC_COLS), figsize=(16, 4))
    for ax, col in zip(axes, NUMERIC_COLS):
        sns.boxplot(lab, x=TARGET, y=col, hue=TARGET, palette=PALETTE, legend=False, ax=ax)
        ax.set(xlabel="", title=col)
    fig.suptitle("Outliers & spread by target", fontsize=14)
    save(fig, "04_boxplots")


def plot_categorical(df: pd.DataFrame) -> None:
    lab = with_labels(df)
    cols = BINARY_COLS + CATEGORICAL_COLS
    fig, axes = plt.subplots(2, 4, figsize=(18, 8))
    for ax, col in zip(axes.flat, cols):
        rate = lab.groupby(col)[TARGET].apply(lambda s: (s == "disease").mean())
        n = lab[col].value_counts().reindex(rate.index)
        ax.bar(rate.index.astype(str), rate.values, color="#D1495B", alpha=0.8)
        for i, (r, c) in enumerate(zip(rate.values, n.values)):
            ax.text(i, r + 0.02, f"n={c}", ha="center", fontsize=8)
        ax.set(title=col, ylim=(0, 1.1), ylabel="disease rate")
        ax.tick_params(axis="x", rotation=25)
    fig.suptitle("Disease rate per category", fontsize=14)
    save(fig, "05_categorical_disease_rate")


def plot_correlation(df: pd.DataFrame) -> pd.Series:
    corr = df.corr(numeric_only=True)
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r",
                center=0, vmin=-1, vmax=1, square=True, ax=ax)
    ax.set_title("Correlation heatmap")
    save(fig, "06_correlation_heatmap")

    target_corr = corr[TARGET].drop(TARGET).sort_values()
    fig, ax = plt.subplots(figsize=(7, 5))
    target_corr.plot.barh(ax=ax, color=["#4C9F70" if v < 0 else "#D1495B" for v in target_corr])
    ax.set(title="Correlation with target", xlabel="Pearson r")
    save(fig, "07_target_correlation")
    return target_corr


def plot_pairs(df: pd.DataFrame) -> None:
    lab = with_labels(df)
    g = sns.pairplot(lab[NUMERIC_COLS + [TARGET]], hue=TARGET, palette=PALETTE,
                     corner=True, plot_kws={"alpha": 0.6, "s": 18})
    g.figure.suptitle("Pairwise relationships (numeric)", y=1.02)
    save(g.figure, "08_pairplot")


def write_summary(raw, df, target_corr) -> None:
    lines = [
        "# EDA summary\n",
        f"- Raw shape: {raw.shape}, cleaned shape: {df.shape}",
        f"- Missing (raw): {raw.isna().sum()[raw.isna().sum() > 0].to_dict()}",
        f"- Class balance: {df[TARGET].value_counts().to_dict()} "
        f"({df[TARGET].mean():.1%} positive)",
        "\n## Descriptive stats (numeric)\n",
        df[NUMERIC_COLS].describe().round(2).to_markdown(),
        "\n## Correlation with target\n",
        target_corr.round(3).to_frame("r").to_markdown(),
    ]
    out = ROOT / "reports" / "eda_summary.md"
    out.write_text("\n".join(lines))
    print(f"[md] {out.relative_to(ROOT)}")


def main() -> None:
    raw = load_raw(RAW_FILE)
    df = pd.read_csv(CLEAN_FILE)
    plot_missing(raw)
    plot_class_balance(df)
    plot_numeric_hists(df)
    plot_boxplots(df)
    plot_categorical(df)
    target_corr = plot_correlation(df)
    plot_pairs(df)
    write_summary(raw, df, target_corr)


if __name__ == "__main__":
    main()
