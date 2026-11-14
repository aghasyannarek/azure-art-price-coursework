"""Recompute matched experiment summaries and export report figures."""
import csv
import json
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.data import digest, json_write
from tools.compare import summarize


def build(root=Path(".")):
    paths = sorted((root / "downloads/scaling").glob("*/run.json"))
    comparison = summarize(paths)  # Validate paired seeds, topology, data/code/config.
    (root / "reports/comparison.md").write_text(comparison, encoding="utf-8")
    results = [json.loads(p.read_text()) for p in paths]
    rows = []
    for run in results:
        job = run["job_name"]
        meta = json.loads((root / "reports/evidence/jobs" / job / "azure-job-summary.json").read_text())
        recorded = meta["mlflow"]
        rows.append({"job_name": job, "seed": run["config"]["seed"], "nodes": run["node_count"],
                     "train_seconds": run["timing"]["train_seconds"],
                     "loop_seconds": run["timing"]["train_validation_loop_seconds"],
                     "script_seconds": run["timing"]["script_seconds_before_artifact_upload"],
                     "mlflow_recorded_seconds": (recorded["end_time_ms"] - recorded["start_time_ms"]) / 1000,
                     "test_mae": run["metrics"]["test_mae"], "test_rmse": run["metrics"]["test_rmse"],
                     "test_count": run["metrics"]["test_count"], "best_epoch": run["metrics"]["best_epoch"],
                     "process_cpu_seconds_total": sum(r["process_cpu_seconds"] for r in run["ranks"]),
                     "peak_rank_rss_mib": max(r["peak_process_rss_mb"] for r in run["ranks"])})
    groups = {}
    fields = [k for k in rows[0] if k not in ("job_name", "seed", "nodes")]
    for nodes in (1, 2):
        part = [r for r in rows if r["nodes"] == nodes]
        groups[str(nodes)] = {key: {"mean": statistics.mean(r[key] for r in part),
                                    "sample_sd": statistics.stdev(r[key] for r in part)} for key in fields}
    speedup = groups["1"]["train_seconds"]["mean"] / groups["2"]["train_seconds"]["mean"]
    price = json.loads((root / "reports/azure-retail-price.json").read_text())["rows"][0]
    assert price["currencyCode"] == "USD" and price["unitOfMeasure"] == "1 Hour"
    rate = price["retailPrice"]
    output = {"runs": rows, "aggregate": groups, "speedup": speedup, "efficiency": speedup / 2,
              "currency": results[0]["currency"], "source_commit": results[0]["git_commit"],
              "dataset_sha256": results[0]["dataset_sha256"],
              "retail_vm_rate_usd_hour": rate,
              "training_node_hour_cost_proxy_usd": sum(r["nodes"] * r["train_seconds"] for r in rows) / 3600 * rate,
              "mlflow_window_node_hour_cost_proxy_usd": sum(r["nodes"] * r["mlflow_recorded_seconds"] for r in rows) / 3600 * rate,
              "cost_scope": "VM-only proxies, not invoices; omit idle/provisioning outside the recorded window, storage, registry and other services.",
              "interval_definition": "Error bars are sample SD of three runs, not confidence intervals.",
              "samples_per_epoch": results[0]["samples_per_epoch"],
              "dropped_samples_per_epoch": results[0]["dropped_train_samples_per_epoch"]}
    json_write(root / "reports/scaling-summary.json", output)
    with (root / "reports/scaling-runs.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    data = root / "data/prepared/artworks-v2"
    if (data / "manifest.json").exists():
        if digest(data / "manifest.json") != output["dataset_sha256"]:
            raise ValueError("Reference baseline data differs from scaling data")
        with np.load(data / "train.npz", allow_pickle=False) as archive:
            median = float(np.median(archive["y"]))
        with np.load(data / "test.npz", allow_pickle=False) as archive:
            error = median - archive["y"]
        json_write(root / "reports/median-reference.json", {
            "purpose": "Descriptive train-median reference; not used in search or selection",
            "train_median_price_eur": median, "test_count": len(error),
            "test_mae": float(np.mean(np.abs(error))), "test_rmse": float(np.sqrt(np.mean(error**2)))})
    destination = root / "reports/figures"
    destination.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "FreeSans", "font.size": 11, "axes.titlesize": 15,
                         "axes.labelsize": 12, "figure.facecolor": "white", "axes.facecolor": "white",
                         "axes.edgecolor": "#30343b", "text.color": "#20252c", "axes.labelcolor": "#20252c"})
    colors = ["#3655A5", "#C78926"]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    means = [groups[str(n)]["train_seconds"]["mean"] for n in (1, 2)]
    sds = [groups[str(n)]["train_seconds"]["sample_sd"] for n in (1, 2)]
    bars = ax.bar([0, 1], means, yerr=sds, capsize=6, color=colors, width=.55, edgecolor="#30343b", linewidth=.8)
    bars[1].set_hatch("//")
    for i, nodes in enumerate((1, 2)):
        values = [r["train_seconds"] for r in sorted(rows, key=lambda r: r["seed"]) if r["nodes"] == nodes]
        ax.scatter(np.array([i-.05, i, i+.05]), values, s=22, color="#20252c", zorder=4)
        ax.annotate(f"{means[i]:.2f} ± {sds[i]:.2f}", (i, means[i] + sds[i]), xytext=(0, 10), textcoords="offset points", ha="center")
    ax.set_xticks([0, 1], ["1 հանգույց", "2 հանգույց (DDP)"])
    ax.set_ylabel("Ուսուցման ժամանակը, վրկ")
    ax.set_title("Ուսուցման ժամանակը Azure-ի հանգույցներում", loc="left", pad=18)
    ax.set_ylim(0, max(m+s for m, s in zip(means, sds))*1.25)
    ax.grid(axis="y", color="#d8dce3", linewidth=.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(.12, .025, "30 շրջան, 128 ընդհանուր փաթեթ, երեք զույգ կրկնություն\nՍյուները միջիններն են, գծերը՝ ստանդարտ շեղումը, կետերը՝ առանձին փորձերը։", fontsize=9)
    fig.subplots_adjust(left=.12, right=.97, top=.85, bottom=.20)
    fig.savefig(destination / "training-time.png", dpi=180)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for i, nodes in enumerate((1, 2)):
        values = [groups[str(nodes)][k]["mean"] for k in ("test_mae", "test_rmse")]
        deviations = [groups[str(nodes)][k]["sample_sd"] for k in ("test_mae", "test_rmse")]
        x = np.arange(2) + (i-.5)*.32
        bars = ax.bar(x, values, .30, yerr=deviations, capsize=5, color=colors[i], edgecolor="#30343b", linewidth=.8, label=f"{nodes} հանգույց" + (" (DDP)" if nodes == 2 else ""))
        if nodes == 2:
            for bar in bars: bar.set_hatch("//")
        for pos, value, sd in zip(x, values, deviations):
            ax.annotate(f"{value:.2f}", (pos, value+sd), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=10)
    ax.set_xticks([0, 1], ["MAE", "RMSE"])
    ax.set_ylabel("Գնային սխալը, EUR")
    ax.set_title("Նույն փորձարկման հավաքածուի գնային սխալները", loc="left", pad=18)
    ax.set_ylim(bottom=0)
    ax.margins(y=.20)
    ax.grid(axis="y", color="#d8dce3", linewidth=.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    fig.text(.12, .03, "6,236 փորձարկման օրինակ, երեք կրկնություն յուրաքանչյուր կարգավորման համար\nՈւղղահայաց գծերը ցույց են տալիս ընտրանքային ստանդարտ շեղումը։", fontsize=9)
    fig.subplots_adjust(left=.12, right=.97, top=.85, bottom=.20)
    fig.savefig(destination / "prediction-error.png", dpi=180)
    plt.close(fig)
    print(json.dumps({"speedup": speedup, "efficiency": speedup/2, "aggregate": groups}, indent=2))


if __name__ == "__main__":
    build()
