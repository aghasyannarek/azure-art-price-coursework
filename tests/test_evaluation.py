import json
import tempfile
import unittest
from argparse import Namespace
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np
import torch

from src.data import digest, json_write
from src.evaluate import run
from src.train import model_for


class EvaluationTests(unittest.TestCase):
    def fixture(self, root):
        data, model = root / "data", root / "model"
        data.mkdir(); model.mkdir()
        np.savez_compressed(data / "test.npz", x=np.zeros((3, 2), dtype=np.float32), y=np.array([8., 12., 15.], dtype=np.float64))
        (data / "features.json").write_text('{"fixture": true}\n')
        json_write(data / "manifest.json", {"currency": "DEMO", "files": {"test.npz": digest(data / "test.npz")}})
        net = model_for(2, 4)
        with torch.no_grad():
            for parameter in net.parameters(): parameter.zero_()
            net[-1].bias.fill_(torch.log1p(torch.tensor(10.)).item())
        torch.save({"state_dict": net.state_dict(), "input_features": 2, "width": 4,
                    "dataset_sha256": digest(data / "manifest.json")}, model / "model.pt")
        (model / "features.json").write_bytes((data / "features.json").read_bytes())
        json_write(model / "selection.json", {"job_name": "SYNTHETIC-unit-test", "selected_utc": "2026-01-01T00:00:00Z",
                                              "model_sha256": digest(model / "model.pt"), "dataset_sha256": digest(data / "manifest.json")})
        return Namespace(data=str(data), model_dir=str(model), output=str(root / "out"), no_mlflow=True)

    def test_only_frozen_checkpoint_and_test_split_are_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixture(Path(tmp))
            with redirect_stdout(StringIO()): run(args)
            result = json.loads((Path(args.output) / "evaluation.json").read_text())
            self.assertEqual(result["metrics"]["test_count"], 3)
            self.assertAlmostEqual(result["metrics"]["test_mae"], 3., places=5)
            self.assertAlmostEqual(result["metrics"]["test_rmse"], np.sqrt(11), places=5)

    def test_changed_checkpoint_is_rejected_before_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixture(Path(tmp))
            with (Path(args.model_dir) / "model.pt").open("ab") as stream: stream.write(b"modified")
            with self.assertRaisesRegex(ValueError, "Frozen checkpoint differs"):
                run(args)
            self.assertFalse(Path(args.output).exists())
