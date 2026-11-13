"""Select by validation only, freeze/register the winner, and evaluate without fitting."""
import argparse
import json
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from src.data import digest, json_write
from tools.run_experiments import ROOT, az, collect, tracking_client, wait_for_job


def select(parent, destination=None):
    children = az(['job', 'list', '--parent-job-name', parent])
    if len(children) != 6 or any(c['status'] != 'Completed' for c in children):
        raise ValueError('The predeclared six-trial sweep must finish before selection')
    client, trials = tracking_client(), []
    for child in children:
        name = child['name']
        existing = ROOT / 'downloads/sweep' / name / 'run.json'
        run = json.loads(existing.read_text()) if existing.exists() else collect(name, 'sweep', job=child, client=client)
        if any(key.startswith('test_') for key in run['metrics']):
            raise ValueError('Sweep trial unexpectedly contains held-out test metrics')
        trials.append({'job_name': name, 'config': run['config'], 'metrics': run['metrics'],
                       'dataset_sha256': run['dataset_sha256'], 'git_commit': run['git_commit'],
                       'timing': run['timing']})
    if len({r['dataset_sha256'] for r in trials}) != 1 or len({r['git_commit'] for r in trials}) != 1:
        raise ValueError('Sweep trial data or source versions differ')
    winner = min(trials, key=lambda r: (r['metrics']['validation_rmse'], r['job_name']))
    selected = {**winner, 'parent_sweep': parent, 'criterion': 'minimum validation_rmse; job name breaks exact ties',
                'selected_utc': datetime.now(timezone.utc).isoformat()}
    source = ROOT / 'downloads/sweep' / winner['job_name']
    selected['model_sha256'] = digest(source / 'model.pt')
    destination = Path(destination) if destination is not None else ROOT / 'models/best'
    if (destination / 'selection.json').exists():
        previous = json.loads((destination / 'selection.json').read_text())
        if (previous['model_sha256'], previous['job_name'], previous['parent_sweep']) != (selected['model_sha256'], selected['job_name'], parent):
            raise ValueError('A different selection is already frozen; choose a new --model-dir and model version')
        selected = previous
    else:
        destination.mkdir(parents=True, exist_ok=True)
        for filename in ('model.pt', 'features.json', 'manifest.json', 'run.json'):
            shutil.copyfile(source / filename, destination / filename)
        json_write(destination / 'selection.json', selected)
    json_write(ROOT / 'reports/sweep-results.json', {'parent_sweep': parent, 'trials': trials, 'selection': selected})
    return selected, destination


def register(selected, directory, version):
    # A separate upload folder avoids repository source-ignore rules for *.pt.
    with tempfile.TemporaryDirectory(prefix='art-price-model-') as temporary:
        for path in directory.iterdir():
            if path.is_file(): shutil.copyfile(path, Path(temporary) / path.name)
        model = az(['model', 'create', '--name', 'art-price-regressor', '--version', version,
                    '--type', 'custom_model', '--path', temporary,
                    '--tags', f"source_job={selected['job_name']}", f"sha256={selected['model_sha256']}"])
    json_write(ROOT / 'reports/registered-model.json', {'name': model['name'], 'version': str(model['version']),
               'type': model['type'], 'model_sha256': selected['model_sha256'],
               'source_training_job': selected['job_name'], 'region': 'northeurope'})


def evaluate(version):
    dirty = subprocess.check_output(['git', 'status', '--porcelain', '--', 'src', 'tools', 'azure'], cwd=ROOT, text=True)
    if dirty.strip(): raise ValueError('Commit evaluation source and configuration first')
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    name = 'art-final-evaluation-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f')
    job = az(['job', 'create', '--file', str(ROOT / 'azure/jobs/evaluate.yaml'), '--name', name,
              '--set', f'environment_variables.COURSEWORK_GIT_COMMIT={commit}',
              f'inputs.model.path=azureml:art-price-regressor:{version}'])
    with (ROOT / 'reports/job-index.jsonl').open('a') as f:
        f.write(json.dumps({'job_name': name, 'mode': 'final-evaluation', 'git_commit': commit,
                            'submitted_utc': datetime.now(timezone.utc).isoformat()})+'\n')
    job = wait_for_job(name)
    raw = ROOT / 'downloads/raw' / name; raw.mkdir(parents=True, exist_ok=True)
    subprocess.run(['az','ml','job','download','--name',name,'--all','--download-path',str(raw),
                    '-g','rg-art-coursework','-w','ml-art-coursework'], check=True)
    result = json.loads((raw / 'artifacts/outputs/evaluation.json').read_text())
    if result['job_name'] != name: raise ValueError('Evaluation artifact job mismatch')
    remote = tracking_client().get_run(name)
    json_write(ROOT / 'reports/final-evaluation-job.json', {
        'job_name': name, 'status': job['status'],
        'created_utc': job.get('creation_context', {}).get('created_at'),
        'resources': job.get('resources'), 'region': 'northeurope',
        'environment': 'art-price-cpu:1', 'model': f'art-price-regressor:{version}',
        'mlflow': {'status': remote.info.status, 'start_time_ms': remote.info.start_time,
                   'end_time_ms': remote.info.end_time, 'metrics': remote.data.metrics}})
    json_write(ROOT / 'reports/final-evaluation.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--sweep', required=True)
    parser.add_argument('--model-version', default='1')
    parser.add_argument('--select-only', action='store_true')
    parser.add_argument('--model-dir', type=Path, default=ROOT / 'models/best',
                        help='Use a separate directory for each new experiment selection')
    args=parser.parse_args()
    selected,directory=select(args.sweep,args.model_dir)
    if not args.select_only:
        register(selected,directory,args.model_version)
        evaluate(args.model_version)
