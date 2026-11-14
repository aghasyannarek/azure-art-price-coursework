"""Summarize only matched real Azure one-node/two-node experiments."""
import argparse
import json
import statistics
from pathlib import Path


def summarize(paths):
    records = [json.loads(p.read_text()) for p in paths]
    if not records:
        raise ValueError("No run.json files found")
    if any(r["dataset_kind"] != "real" or r["job_name"] == "local" for r in records):
        raise ValueError("Only real Azure jobs belong in the final comparison")
    signatures = {json.dumps({"dataset": r["dataset_sha256"], "config": {k: v for k, v in r["config"].items() if k != "seed"},
                              "currency": r["currency"], "commit": r["git_commit"], "versions": r["versions"]}, sort_keys=True)
                  for r in records}
    if len(signatures) != 1:
        raise ValueError("Mismatched data/code/versions/hyperparameters; compare each experiment separately")
    if records[0]["currency"].upper() == "UNKNOWN":
        raise ValueError("Verify price currency first")
    by_nodes = {1: {}, 2: {}}
    for r in records:
        nodes, seed = r["node_count"], r["config"]["seed"]
        if nodes not in by_nodes or r["world_size"] != nodes:
            raise ValueError("Expected one process per node on exactly one or two distinct hosts")
        if "test_rmse" not in r["metrics"]:
            raise ValueError("Missing held-out evaluation; exclude sweep trials")
        if seed in by_nodes[nodes]:
            raise ValueError("Duplicate seed/topology; use a unique paired-seed set")
        by_nodes[nodes][seed] = r
    seeds = sorted(by_nodes[1])
    if len(seeds) < 3 or set(seeds) != set(by_nodes[2]):
        raise ValueError("Need at least three identical seeds in both topology groups")
    lines = ["# Azure փորձերի համեմատություն", "", f'Արժույթի միավոր՝ {records[0]["currency"]}։ Կրկնություններ՝ {len(seeds)}։', "",
             "| Հանգույցներ | Ուսուցման վրկ, միջին ± շեղում | Փորձարկման MAE միջին | Փորձարկման RMSE միջին |", "|---|---:|---:|---:|"]
    means = {}
    for nodes, group in by_nodes.items():
        times = [r["timing"]["train_seconds"] for r in group.values()]
        means[nodes] = statistics.mean(times)
        mae = statistics.mean(r["metrics"]["test_mae"] for r in group.values())
        rmse = statistics.mean(r["metrics"]["test_rmse"] for r in group.values())
        lines.append(f"| {nodes} | {means[nodes]:.4f} ± {statistics.stdev(times):.4f} | {mae:.4f} | {rmse:.4f} |")
    if means[2] <= 0:
        raise ValueError("Nonpositive training duration")
    speedup = means[1] / means[2]
    lines += ["", f"S = mean(T1)/mean(T2) = {speedup:.4f}։ E = S/2 = {speedup / 2:.4f}։", "",
              "Սա ուսուցման ժամանակի հարաբերությունն է։ Azure-ի հերթը, միջավայրի կառուցումը, տվյալների բեռնումը և արդյունքների փոխանցումը ներառված չեն։",
              "Մեքենայի տեսակը, հատկացված ժամանակը և հաշվառված արժեքը պահպանված են Azure-ի գործարկման ու ծախսային գրառումներում։", "",
              "## Փորձերի նույնացուցիչներ", ""]
    for r in sorted(records, key=lambda r: (r["node_count"], r["config"]["seed"])):
        lines.append(f'- `{r["job_name"]}` — հանգույցներ={r["node_count"]}, սկզբնարժեք={r["config"]["seed"]}')
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--runs", required=True, help="Directory containing downloaded scaling runs only")
    p.add_argument("--output", default="reports/comparison.md")
    a = p.parse_args()
    result = summarize(list(Path(a.runs).rglob("run.json")))
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    Path(a.output).write_text(result, encoding="utf-8")
    print(result)
