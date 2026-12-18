import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


ROOT_DIR = Path(__file__).resolve().parents[1]

REPORTS_DIR = ROOT_DIR / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

LEGAL_REPORT = REPORTS_DIR / "legal_results_v2.json"

CONFIGURATIONS = [
    ("natasha", "classic", "Natasha"),
    ("yandex", "zero-shot", "YandexGPT Zero-shot"),
    ("yandex", "few-shot", "YandexGPT Few-shot"),
    ("yandex", "structured", "YandexGPT Structured"),
    ("ollama", "structured", "Qwen3-8B Structured"),
]

SPLITS = {
    "dev": 20,
    "test": 100,
}


sns.set_theme(style="whitegrid")

plt.rcParams.update({
    "figure.dpi": 120,
    "savefig.dpi": 200,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def load_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def load_benchmark_results():
    rows = []

    for split, limit in SPLITS.items():
        for backend, strategy, name in CONFIGURATIONS:
            prefix = (
                f"{backend}_{strategy}_{split}_{limit}"
            )

            metrics_path = (
                REPORTS_DIR / f"{prefix}_metrics.json"
            )

            coverage_path = (
                REPORTS_DIR / f"{prefix}_coverage.json"
            )

            metrics = load_json(metrics_path)
            coverage = load_json(coverage_path)

            metrics = metrics.get("metrics", metrics)
            coverage = coverage.get("metrics", coverage)

            conditional = coverage["conditional"]

            rows.append({
                "name": name,
                "backend": backend,
                "model": metrics.get("model"),
                "strategy": strategy,
                "split": split,
                "documents": metrics["documents"],
                "precision": metrics["micro"]["precision"],
                "recall": metrics["micro"]["recall"],
                "f1": metrics["micro"]["f1"],
                "macro_f1": metrics["macro"]["f1"],
                "conditional_f1": (
                    conditional["micro"]["f1"]
                ),
                "coverage": (
                    coverage["document_coverage"]
                ),
                "content_filter_rate": (
                    coverage["content_filter_rate"]
                ),
                "raw_json_validity": (
                    metrics.get("raw_json_validity")
                ),
                "json_validity": (
                    metrics.get("json_validity")
                ),
                "schema_validity": (
                    metrics.get("schema_validity")
                ),
                "document_exact_match": (
                    metrics.get("document_exact_match")
                ),
                "mean_latency": (
                    metrics.get("mean_latency")
                ),
                "total_tokens": (
                    metrics.get("total_tokens")
                ),
            })

    return pd.DataFrame(rows)


def save_figure(fig, filename):
    path = FIGURES_DIR / filename

    fig.tight_layout()

    fig.savefig(
        path,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close(fig)

    print(f"Saved: {path.name}")


def annotate_bars(ax, fmt="%.3f"):
    for container in ax.containers:
        ax.bar_label(
            container,
            fmt=fmt,
            padding=3,
            fontsize=9,
        )


def plot_model_comparison(data):
    test = (
        data[data["split"] == "test"]
        .sort_values("f1")
        .set_index("name")
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    test[["f1", "conditional_f1"]].plot.barh(
        ax=ax,
        color=["#2563EB", "#10B981"],
        width=0.75,
    )

    ax.set_title(
        "NER Benchmark: End-to-End vs Conditional F1"
    )

    ax.set_xlabel("Micro-F1")
    ax.set_ylabel("")
    ax.set_xlim(0, 1.12)

    ax.legend([
        "End-to-end F1",
        "Conditional F1",
    ])

    annotate_bars(ax)

    save_figure(
        fig,
        "model_comparison.png",
    )


def plot_coverage(data):
    test = (
        data[data["split"] == "test"]
        .sort_values("coverage")
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.barh(
        test["name"],
        test["coverage"] * 100,
        color="#10B981",
        label="Successfully processed",
    )

    ax.barh(
        test["name"],
        (1 - test["coverage"]) * 100,
        left=test["coverage"] * 100,
        color="#EF4444",
        label="Unsuccessful",
    )

    ax.set_title(
        "Document Coverage on NERUS Test Set"
    )

    ax.set_xlabel("Documents (%)")
    ax.set_xlim(0, 100)
    ax.legend(loc="lower center")

    for index, value in enumerate(
        test["coverage"]
    ):
        ax.text(
            value * 50,
            index,
            f"{value * 100:.0f}%",
            ha="center",
            va="center",
            color="white",
            fontweight="bold",
        )

    save_figure(
        fig,
        "coverage_comparison.png",
    )


def plot_dev_vs_test(data):
    pivot = data.pivot(
        index="name",
        columns="split",
        values="f1",
    )

    pivot = pivot.sort_values("test")

    fig, ax = plt.subplots(figsize=(11, 6))

    pivot[["dev", "test"]].plot.barh(
        ax=ax,
        color=["#94A3B8", "#2563EB"],
        width=0.75,
    )

    ax.set_title("NER Generalization: DEV vs TEST")
    ax.set_xlabel("Micro-F1")
    ax.set_ylabel("")
    ax.set_xlim(0, 1.12)

    ax.legend([
        "DEV: 20 documents",
        "TEST: 100 documents",
    ])

    annotate_bars(ax)

    save_figure(
        fig,
        "dev_vs_test.png",
    )


def plot_precision_recall(data):
    test = (
        data[data["split"] == "test"]
        .sort_values("f1")
        .set_index("name")
    )

    fig, ax = plt.subplots(figsize=(11, 7))

    test[["precision", "recall", "f1"]].plot.barh(
        ax=ax,
        color=[
            "#2563EB",
            "#F59E0B",
            "#10B981",
        ],
        width=0.8,
    )

    ax.set_title(
        "Precision, Recall and F1 on NERUS"
    )

    ax.set_xlabel("Score")
    ax.set_ylabel("")
    ax.set_xlim(0, 1.12)

    ax.legend([
        "Precision",
        "Recall",
        "F1",
    ])

    annotate_bars(ax)

    save_figure(
        fig,
        "precision_recall_f1.png",
    )


def plot_latency(data):
    test = (
        data[data["split"] == "test"]
        .sort_values("mean_latency")
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.barh(
        test["name"],
        test["mean_latency"],
        color="#64748B",
    )

    ax.set_title("Mean Inference Latency")
    ax.set_xlabel("Seconds per document")

    annotate_bars(ax, fmt="%.3f s")

    max_latency = test["mean_latency"].max()

    ax.set_xlim(0, max_latency * 1.25)

    save_figure(
        fig,
        "latency_comparison.png",
    )


def plot_legal_accuracy():
    metrics = load_json(LEGAL_REPORT)["metrics"]

    data = pd.DataFrame({
        "Strict": (
            metrics["strict_accuracy_by_field"]
        ),
        "Semantic": (
            metrics["semantic_accuracy_by_field"]
        ),
    })

    fig, ax = plt.subplots(figsize=(10, 5))

    data.plot.barh(
        ax=ax,
        color=["#2563EB", "#10B981"],
        width=0.75,
    )

    ax.set_title(
        "Legal Information Extraction Accuracy"
    )

    ax.set_xlabel("Field accuracy")
    ax.set_ylabel("")
    ax.set_xlim(0, 1.12)

    annotate_bars(ax)

    save_figure(
        fig,
        "legal_accuracy.png",
    )


def plot_json_validity():
    metrics = load_json(LEGAL_REPORT)["metrics"]

    labels = [
        "Raw JSON",
        "Parsed JSON",
        "Schema Validation",
    ]

    values = [
        metrics["raw_json_validity"],
        metrics["json_validity"],
        metrics["schema_validity"],
    ]

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.bar(
        labels,
        values,
        color=[
            "#EF4444",
            "#10B981",
            "#2563EB",
        ],
        width=0.55,
    )

    ax.set_title("Legal JSON Parsing Reliability")
    ax.set_ylabel("Validity rate")
    ax.set_ylim(0, 1.15)

    annotate_bars(ax)

    save_figure(
        fig,
        "legal_json_validity.png",
    )


def main():
    FIGURES_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    data = load_benchmark_results()

    csv_path = (
        REPORTS_DIR / "benchmark_summary.csv"
    )

    data.to_csv(
        csv_path,
        index=False,
        encoding="utf-8",
    )

    print(f"Saved: {csv_path.name}")

    plot_model_comparison(data)
    plot_coverage(data)
    plot_dev_vs_test(data)
    plot_precision_recall(data)
    plot_latency(data)
    plot_legal_accuracy()
    plot_json_validity()

    print("\nTEST RESULTS\n")

    columns = [
        "name",
        "precision",
        "recall",
        "f1",
        "conditional_f1",
        "coverage",
        "mean_latency",
    ]

    print(
        data[data["split"] == "test"][columns]
        .sort_values("f1", ascending=False)
        .round(4)
        .to_string(index=False)
    )

    print("\nReport generation completed.")


if __name__ == "__main__":
    main()