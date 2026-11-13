"""Run the bounded, paired Azure experiment plan and collect inspectable evidence.

Completed jobs are reused on resume. A failed job stops the plan for diagnosis.
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from src.data import digest, json_write

ROOT = Path(__file__).resolve().parents[1]
GROUP = "rg-art-coursework"
WORKSPACE = "ml-art-coursework"


def az(arguments):
    scope = ["-g", GROUP] + ([] if arguments[0] == "workspace" else ["-w", WORKSPACE])
    command = ["az", "ml", *arguments, *scope, "-o", "json", "--only-show-errors"]
    attempts = 5 if arguments[1] in {"show", "list"} else 1
    for attempt in range(attempts):
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode == 0:
            return json.loads(result.stdout)
        if attempt + 1 == attempts:
            raise RuntimeError(f"Azure {arguments[:2]} failed: {result.stderr.strip()}")
        print(f"Azure read failed; retry {attempt + 1}/{attempts}", flush=True)
        time.sleep(10)



def wait_for_job(name):
    previous, last_print = None, 0
    while True:
        job = az(["job", "show", "--name", name])
        status = job["status"]
        if status != previous or time.monotonic() - last_print > 55:
            print(f"{name}: {status}", flush=True)
            previous, last_print = status, time.monotonic()
        if status == "Completed":
            return job
        if status in {"Failed", "Canceled", "NotResponding", "Paused"}:
            raise RuntimeError(f"Job {name} ended with {status}; diagnose before resubmitting")
        time.sleep(15)


def tracking_client():
    from mlflow import MlflowClient
    workspace = az(["workspace", "show", "--name", WORKSPACE])
    return MlflowClient(tracking_uri=workspace["mlflow_tracking_uri"])


def collect(name, category, job=None, client=None):
    job = job or az(["job", "show", "--name", name])
    if job["status"] != "Completed":
        raise ValueError("Only completed jobs can be collected as successful evidence")
    raw = ROOT / "downloads/raw" / name
    raw.mkdir(parents=True, exist_ok=True)
    json_write(raw / "azure-job.json", job)
    log = raw / "download.log"
    with log.open("w") as stream:
        subprocess.run(["az", "ml", "job", "download", "--name", name, "--all", "--download-path", str(raw),
                        "-g", GROUP, "-w", WORKSPACE], stdout=stream, stderr=subprocess.STDOUT, check=True)
    source = raw / "artifacts/outputs"
    if not (source / "run.json").exists():
        raise ValueError(f"Missing training result: {source}")
    run = json.loads((source / "run.json").read_text())
    if run["job_name"] != name:
        raise ValueError("Artifact job ID does not match the requested job")
    destination = ROOT / "downloads" / category / name
    destination.mkdir(parents=True, exist_ok=True)
    evidence = ROOT / "reports/evidence/jobs" / name
    evidence.mkdir(parents=True, exist_ok=True)
    for filename in ("run.json", "history.json", "manifest.json", "features.json", "model.pt", "pip-freeze.txt"):
        if (source / filename).exists():
            shutil.copyfile(source / filename, destination / filename)
            if filename != "model.pt" and filename != "features.json":
                shutil.copyfile(source / filename, evidence / filename)
    record = {"job_name": name, "category": category, "status": job["status"],
              "experiment_name": job.get("experiment_name"),
              "created_utc": job.get("creation_context", {}).get("created_at"),
              "resources": job.get("resources"), "distribution": job.get("distribution"),
              "region": "northeurope", "vm_size": "Standard_DS2_v2",
              "environment": "art-price-cpu:1", "data_asset": "art-prices:2",
              "model_sha256": digest(source / "model.pt"), "model_bytes": (source / "model.pt").stat().st_size,
              "collected_utc": datetime.now(timezone.utc).isoformat()}
    if client is not None:
        remote = client.get_run(name)
        record["mlflow"] = {"status": remote.info.status, "start_time_ms": remote.info.start_time,
                            "end_time_ms": remote.info.end_time, "metrics": remote.data.metrics}
    json_write(evidence / "azure-job-summary.json", record)
    print(f"Collected {name} -> {destination.relative_to(ROOT)}", flush=True)
    return run


def submit(mode, seed):
    logs = ROOT / "downloads/submission-logs"
    logs.mkdir(parents=True, exist_ok=True)
    with (logs / f"{mode}-{seed}-{time.time_ns()}.log").open("w") as stream:
        subprocess.run([sys.executable, "tools/submit.py", mode, "--seed", str(seed)], cwd=ROOT,
                       stdout=stream, stderr=subprocess.STDOUT, check=True)
    record = json.loads((ROOT / "reports/job-index.jsonl").read_text().splitlines()[-1])
    if record["mode"] != mode or record["seed"] != seed:
        raise ValueError("Unexpected job-index record after submission")
    print(f"Submitted {record['job_name']}", flush=True)
    return record["job_name"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sweep", action="store_true", help="Run the six-trial random search after scaling")
    parser.add_argument("--collect", help="Collect one already completed job")
    parser.add_argument("--category", default="pilot", choices=["pilot", "scaling", "sweep", "final"])
    parser.add_argument("--plan", type=Path, default=ROOT / "reports/experiment-plan.json",
                        help="Use a new path for a new source revision; preserve earlier evidence")
    args = parser.parse_args()
    client = tracking_client()
    if args.collect:
        collect(args.collect, args.category, client=client)
        raise SystemExit(0)
    plan_path = args.plan
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if plan_path.exists():
        plan = json.loads(plan_path.read_text())
        if plan["source_commit"] != commit:
            raise SystemExit("Plan commit differs from HEAD; inspect prior jobs before starting another plan")
    else:
        plan = {"source_commit": commit, "seeds": [42, 43, 44], "jobs": {}}
        json_write(plan_path, plan)
    for seed in plan["seeds"]:
        for mode in ("baseline", "ddp"):
            key = f"{mode}-{seed}"
            if key not in plan["jobs"]:
                plan["jobs"][key] = {"job_name": submit(mode, seed)}
                json_write(plan_path, plan)
            name = plan["jobs"][key]["job_name"]
            cached = ROOT / "downloads/scaling" / name / "run.json"
            if plan["jobs"][key].get("status") == "Completed" and cached.exists():
                print(f"Reusing completed {name}", flush=True)
                continue
            job = wait_for_job(name)
            collect(name, "scaling", job=job, client=client)
            plan["jobs"][key]["status"] = "Completed"
            json_write(plan_path, plan)
    if args.sweep:
        if "sweep" not in plan["jobs"]:
            plan["jobs"]["sweep"] = {"job_name": submit("sweep", 42)}
            json_write(plan_path, plan)
        name = plan["jobs"]["sweep"]["job_name"]
        wait_for_job(name)
        plan["jobs"]["sweep"]["status"] = "Completed"
        json_write(plan_path, plan)
    print("Requested Azure experiment plan completed.", flush=True)
