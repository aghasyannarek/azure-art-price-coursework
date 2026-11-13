# Artwork price prediction on Azure Machine Learning

Կուրսային աշխատանք · Նարեկ Աղասյան

**«Արվեստի գործերի գների կանխատեսման մոդելների բաշխված ուսուցման և օպտիմալացման համակարգի մշակում Azure Cloud-ում»**

This project implements a small PyTorch metadata regressor, one-node and two-node CPU DDP training, a separate Azure hyperparameter sweep, and MLflow tracking. The coursework text and instructions are Markdown files.

**Status: 42,246 reviewed print-auction lots prepared; a two-epoch local validation-only training check passed. Azure scaling, tuning and final test evaluation remain pending.** See the [data review](reports/data-review.md) and [current status](docs/STATUS.md).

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

West Europe has sufficient CPU quota, but Azure rejected workspace creation there because of region access restrictions. The next candidate is North Europe: run `bash tools/setup_azure.sh --region northeurope`. The script checks that region's quota, reuses the existing resource group, provisions the workspace and supporting services, configures a cluster with 0–2 nodes, and registers the environment/data. Supporting services can incur charges. Training starts separately. See the [actual setup status](reports/azure-setup-status.md).

## Project files

```text
src/                 Feature processing, training and prediction
tools/               Setup, dataset preparation, job submission and comparison
azure/               Versioned environment, data asset and cluster YAML
azure/jobs/          One-node, two-node DDP and separate sweep jobs
docs/source/         Original coursework brief converted to Markdown
docs/chapters/       Armenian theoretical/design chapters and experiment plan
reports/             Actual exported evidence and comparison after cloud runs
tests/               Leakage, batching, comparison and PyTorch runtime checks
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
