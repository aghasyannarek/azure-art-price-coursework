#!/usr/bin/env bash
# Create coursework workspace/assets and a cluster configured to scale to zero.
# Requires an authenticated Azure CLI. This provisions billable Azure services.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ ! -x .venv/bin/python ]]; then
  printf '%s\n' 'Run bash tools/setup_local.sh first.' >&2
  exit 1
fi

printf '%s\n' 'Registering providers needed by the coursework workspace...'
for provider_namespace in Microsoft.MachineLearningServices Microsoft.Quota Microsoft.Storage Microsoft.KeyVault Microsoft.ContainerRegistry Microsoft.Insights Microsoft.OperationalInsights Microsoft.Compute; do
  az provider register --namespace "$provider_namespace" --wait --only-show-errors
done

.venv/bin/python tools/azure_preflight.py --region westeurope
.venv/bin/python -m tools.check_prepared

az group create --name rg-art-coursework --location westeurope --output table
az ml workspace create --file azure/workspace.yaml --resource-group rg-art-coursework --output table
az ml compute create --file azure/compute.yaml --resource-group rg-art-coursework --workspace-name ml-art-coursework --output table
az ml environment create --file azure/environment.yaml --resource-group rg-art-coursework --workspace-name ml-art-coursework --output table
az ml data create --file azure/data.yaml --resource-group rg-art-coursework --workspace-name ml-art-coursework --output table
az ml compute show --name art-cpu --resource-group rg-art-coursework --workspace-name ml-art-coursework --output table

printf '%s\n' 'Azure setup complete. Workspace, cluster configuration, environment and data asset are registered.'
printf '%s\n' 'Cluster configuration: minimum 0 nodes, maximum 2 nodes. No training job has been submitted by this script.'
