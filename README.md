# Artwork price prediction on Azure Machine Learning

Կուրսային աշխատանք · Նարեկ Աղասյան

**«Արվեստի գործերի գների կանխատեսման մոդելների բաշխված ուսուցման և օպտիմալացման համակարգի մշակում Azure Cloud-ում»**

This project implements a small PyTorch metadata regressor, one-node and two-node CPU DDP training, a separate Azure hyperparameter sweep, and MLflow tracking. The coursework text and instructions are Markdown files.

**Completed:** six real Azure scaling runs, a separate six-trial search, and held-out evaluation of the frozen search winner. All 31 local software tests passed.

- **[Read the complete Armenian coursework](COURSEWORK.md)**
- [Measured results, charts and limitations](reports/experiment-results.md)
- [Defense and explanation guide](docs/06-defense.md)
- [Simple Armenian presentation](presentation/defense-hy.pptx)
- [Full speaking script and Azure demo steps](docs/07-presentation-script.md)
- [Neural-network mathematics, prediction example and technical questions](docs/08-model-math.md)
- [Selected checkpoint and provenance](models/best/selection.json)

The search winner scored **MAE €101.08 / RMSE €251.45** on 6,236 held-out lots. In the controlled scaling experiment, training averaged **23.48 ± 0.14 s on one node** and **61.38 ± 6.43 s on two nodes** (three seeds; sample SD). Speedup was **0.3826**, so this small CPU model became slower with DDP. The search did not establish an accuracy improvement over the fixed baseline. Actual billing is still delayed; the report labels public-rate estimates as VM-only proxies.


## Start here

Open a terminal and run:

```bash
cd /home/aghasyannarek/Projects/azure-art-price-coursework
bash tools/setup_local.sh
```

This installs an isolated Python 3.11 environment and CPU dependencies, then runs the checks. Internet access is required. It does not create Azure resources. After installation, use `source .venv/bin/activate` in each new terminal. The bootstrap uses [uv](https://docs.astral.sh/uv/guides/install-python/) because this computer's default Python is 3.14.

Follow these guides in order:

1. [What each file type means and the project plan](docs/01-start.md)
2. [Download, inspect and prepare the dataset](docs/02-data.md)
3. [Create the Azure workspace and bounded CPU cluster](docs/03-azure.md)
4. [Run the experiments and collect evidence](docs/04-experiments.md)
5. [Create a GitHub repository and push the project](docs/05-github.md)
6. [Understand and defend the coursework](docs/06-defense.md)

The workspace is running in **North Europe**, with a dedicated `Standard_DS2_v2` cluster limited to 0–2 nodes. West Europe rejected new-customer deployment despite sufficient quota; the region change resolved setup. Supporting storage and registry services persist when compute scales to zero. See the [verified setup evidence](reports/azure-verified-setup.json).

Private GitHub repository: [aghasyannarek/azure-art-price-coursework](https://github.com/aghasyannarek/azure-art-price-coursework).

## Project files

```text
src/                 Feature processing, training and prediction
tools/               Setup, dataset preparation, job submission and comparison
azure/               Versioned environment, data asset and cluster YAML
azure/jobs/          One-node, two-node DDP and separate sweep jobs
docs/source/         Original coursework brief converted to Markdown
docs/chapters/       Completed Armenian coursework chapters
reports/             Exported evidence, measured comparisons and figures
tests/               Leakage, batching, evaluation and PyTorch runtime checks
models/best/         Compact frozen search winner and train-fitted encoder
COURSEWORK.md        Complete assembled Armenian manuscript
```

## Local software check

After installing dependencies:

```bash
python tools/demo_data.py
python tools/prepare.py --input data/raw/demo.csv --output data/prepared/demo-v1 --currency DEMO --kind synthetic
python -m src.train --data data/prepared/demo-v1 --output runs/demo-one --epochs 2 --no-mlflow --evaluate-test
python -m torch.distributed.run --standalone --nproc_per_node=2 -m src.train --data data/prepared/demo-v1 --output runs/demo-two --epochs 2 --no-mlflow --evaluate-test
```

Synthetic data checks software only. Two processes on this computer are still one machine. Final coursework evidence requires the real dataset and two distinct Azure compute nodes.

## Experimental controls

Train/validation/test groups are fixed before training. Feature vocabulary, imputation and normalization are fitted on training rows only. A global batch of 128 is split into 64 examples per rank for two-node DDP, with identical shuffled global batches and fixed epoch counts in both configurations. Evaluation partitions have no padding. Rank zero saves the checkpoint selected by validation RMSE. Sweep trials never evaluate the test set.

Training uses MSE on `log1p(price)`; MAE and RMSE are measured after converting predictions to original source price units. Seeds 42, 43 and 44 provide paired scaling repetitions. CPU DDP may be slower for a small tabular model; report the observation honestly.

## Data and references

Source: Mauer (2024), [Art auction result of prints](https://doi.org/10.18150/AEQF8C), RepOD, version 1.0, ODbL 1.0. The reviewed `Sheet1` has 60,060 records; normalization retains 42,246 distinct print-auction lots. The accompanying [publication](https://doi.org/10.3390/app142311006) identifies EUR as the price unit. Grouping combines artist/title, auction lot and image identities. Residual aliases and generic-title grouping remain limitations. Raw and transformed data are excluded from Git; source attribution, preparation scripts, hashes and aggregate checks are included.

See the [bibliography](docs/references.md). Azure job design follows Microsoft's [distributed training](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-train-distributed-gpu?view=azureml-api-2) and [sweep](https://learn.microsoft.com/en-us/azure/machine-learning/reference-yaml-job-sweep?view=azureml-api-2) documentation.

## Use the saved model

After installing dependencies, prediction does not require Azure or the raw dataset:

```bash
python -m src.predict --model-dir models/best --input examples/artworks.csv --output predictions.csv
```

The example input is illustrative. Input columns are `artwork_id,year,area,artist,technique,signature,condition`; `area` is the same outer-area proxy in cm² used during preparation. Predictions are EUR and inherit the documented dataset limitations.

## Evidence and compute lifecycle

The training source is frozen at `588174c35f3c899c99e7234028f86dc3b7c65e96`; later commits add reporting and frozen-model evaluation. [Job evidence](reports/evidence/README.md) records both training configuration and actual cloud artifacts. The cluster minimum is zero, maximum two, and idle timeout was restored to 120 seconds after the batch. A [final live check](reports/compute-final-state.json) confirmed **zero allocated compute nodes**. Workspace storage and registry remain available for coursework review.

Raw/prepared data, local environments, full logs and intermediate checkpoints are excluded from Git. Scripts, attribution, hashes, aggregate evidence and the selected 123 KiB checkpoint are included. Refresh delayed billing later with `python -m tools.capture_cost`.
