"""Independently recompute final price errors with NumPy and check artifact identities."""
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import torch

from src.data import digest, json_write
from src.train import model_for


def verify(root=Path('.')):
    model, data = root / 'models/best', root / 'data/prepared/artworks-v2'
    selected = json.loads((model / 'selection.json').read_text())
    result = json.loads((root / 'reports/final-evaluation.json').read_text())
    job = json.loads((root / 'reports/final-evaluation-job.json').read_text())
    assert selected['model_sha256'] == digest(model / 'model.pt') == result['model_sha256']
    assert selected['dataset_sha256'] == digest(data / 'manifest.json') == result['dataset_sha256']
    assert digest(model / 'features.json') == digest(data / 'features.json')
    manifest = json.loads((data / 'manifest.json').read_text())
    assert digest(data / 'test.npz') == manifest['files']['test.npz']
    assert datetime.fromisoformat(selected['selected_utc']) < datetime.fromisoformat(job['created_utc'])
    checkpoint = torch.load(model / 'model.pt', map_location='cpu', weights_only=True)
    torch.set_num_threads(2)
    net = model_for(checkpoint['input_features'], checkpoint['width'])
    net.load_state_dict(checkpoint['state_dict']); net.eval()
    with np.load(data / 'test.npz', allow_pickle=False) as archive:
        x, y = archive['x'], archive['y']
    with torch.no_grad():
        logits = np.concatenate([net(torch.from_numpy(x[i:i+1024])).squeeze(1).double().numpy()
                                 for i in range(0, len(x), 1024)])
    predictions = np.maximum(np.expm1(logits), 0)
    errors = predictions - y
    metrics = {'test_count': len(y), 'test_mae': float(np.abs(errors).mean()),
               'test_rmse': float(np.sqrt(np.square(errors).mean()))}
    for key in ('test_mae', 'test_rmse'):
        np.testing.assert_allclose(metrics[key], result['metrics'][key], rtol=1e-6, atol=1e-6)
    assert metrics['test_count'] == result['metrics']['test_count'] == 6236
    trials = json.loads((root / 'reports/sweep-results.json').read_text())['trials']
    assert selected['metrics']['validation_rmse'] == min(t['metrics']['validation_rmse'] for t in trials)
    assert all(not any(k.startswith('test_') for k in t['metrics']) for t in trials)
    checked = {'status': 'passed', 'numpy_metrics': metrics,
               'cloud_metrics': result['metrics'], 'relative_tolerance': 1e-6,
               'checkpoint_data_encoder_hashes_match': True, 'selection_predates_evaluation_job': True,
               'winner_uses_validation_only': True}
    json_write(root / 'reports/result-verification.json', checked)
    print(json.dumps(checked, indent=2))


if __name__ == '__main__':
    verify()
