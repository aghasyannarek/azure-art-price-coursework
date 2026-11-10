import copy
import json
import tempfile
import unittest
from pathlib import Path

from tools.compare import summarize


class CompareTests(unittest.TestCase):
    def records(self):
        return [{"dataset_kind": "real", "job_name": f"test-fixture-{n}-{s}", "dataset_sha256": "fixture-hash",
                 "config": {"seed": s, "epochs": 2}, "currency": "TEST", "git_commit": "fixture",
                 "versions": {}, "node_count": n, "world_size": n,
                 "metrics": {"test_mae": 5, "test_rmse": 7}, "timing": {"train_seconds": 10 / n}}
                for n in (1, 2) for s in (42, 43, 44)]

    def write(self, tmp, records):
        paths = []
        for i, r in enumerate(records):
            p = Path(tmp) / f"{i}.json"
            p.write_text(json.dumps(r))
            paths.append(p)
        return paths

    def test_matched_runs_and_speedup(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = summarize(self.write(tmp, self.records()))
            self.assertIn("2.0000", text)

    def test_unmatched_or_synthetic_results_rejected(self):
        for mutate in [lambda r: r[0].update(dataset_kind="synthetic"),
                       lambda r: r[0]["config"].update(epochs=3),
                       lambda r: r[0].update(job_name="local"),
                       lambda r: r.pop()]:
            records = copy.deepcopy(self.records())
            mutate(records)
            with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
                summarize(self.write(tmp, records))
