"""Evaluate the frozen sweep winner once on held-out test data, without fitting."""
import argparse
import json
import os
import shutil
import time
from pathlib import Path

import numpy as np
import torch

from src.data import digest, json_write
from src.train import evaluate, model_for


def run(args):
    start = time.perf_counter()
    data, model_dir, out = Path(args.data), Path(args.model_dir), Path(args.output)
    selection = json.loads((model_dir / "selection.json").read_text())
    if selection["model_sha256"] != digest(model_dir / "model.pt"):
        raise ValueError("Frozen checkpoint differs from recorded selection")
    checkpoint = torch.load(model_dir / "model.pt", map_location="cpu", weights_only=True)
    manifest_hash = digest(data / "manifest.json")
    if checkpoint["dataset_sha256"] != manifest_hash or selection["dataset_sha256"] != manifest_hash:
        raise ValueError("Selected model and test dataset versions differ")
    if digest(model_dir / "features.json") != digest(data / "features.json"):
        raise ValueError("Selected model's feature encoder differs from the dataset encoder")
    manifest = json.loads((data / "manifest.json").read_text())
    if digest(data / "test.npz") != manifest["files"]["test.npz"]:
        raise ValueError("Held-out data checksum failed")
    torch.set_num_threads(2)
    model = model_for(checkpoint["input_features"], checkpoint["width"])
    model.load_state_dict(checkpoint["state_dict"])
    with np.load(data / "test.npz", allow_pickle=False) as archive:
        x, y = torch.from_numpy(archive["x"]), torch.from_numpy(archive["y"])
    metrics = {f"test_{k}": v for k, v in evaluate(model, x, y, 0, 1).items()}
    out.mkdir(parents=True, exist_ok=True)
    result = {"purpose": "Held-out evaluation of a validation-selected, frozen checkpoint; no fitting",
              "job_name": os.getenv("AZUREML_RUN_ID", "local"),
              "source_training_job": selection["job_name"], "selection_utc": selection["selected_utc"],
              "model_sha256": selection["model_sha256"], "dataset_sha256": manifest_hash,
              "currency": manifest["currency"], "metrics": metrics,
              "evaluation_seconds": time.perf_counter() - start,
              "git_commit": os.getenv("COURSEWORK_GIT_COMMIT", "unknown")}
    json_write(out / "evaluation.json", result)
    shutil.copyfile(model_dir / "selection.json", out / "selection.json")
    if not args.no_mlflow:
        import mlflow
        with mlflow.start_run():
            mlflow.log_params({"source_training_job": selection["job_name"], "dataset_sha256": manifest_hash,
                               "model_sha256": selection["model_sha256"], "currency": manifest["currency"]})
            mlflow.log_metrics(metrics)
            mlflow.log_artifacts(str(out), artifact_path="held-out-evaluation")
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True)
    p.add_argument("--model-dir", required=True)
    p.add_argument("--output", default="outputs")
    p.add_argument("--no-mlflow", action="store_true")
    run(p.parse_args())
