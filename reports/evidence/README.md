# Evidence retained for the coursework

`jobs/<job-name>/` contains exported training results, epoch history, the prepared-data manifest, the package list and a sanitized Azure/MLflow summary. Job names identify the actual Azure runs. The pilot is separate from the six scaling runs and the six sweep trials. Full raw Azure responses, logs and intermediate checkpoints remain in ignored `downloads/` and in the user's Azure workspace.

The scaling runs and sweep use source commit `588174c35f3c899c99e7234028f86dc3b7c65e96`. Later commits add collection, reporting and frozen-checkpoint evaluation tools. These later tools do not replace the source revision recorded inside the original training artifacts.

`run.json` stores one process per distinct node, seeds and parameters, dataset SHA256, original-currency errors, timing definitions and per-rank resources. `azure-job-summary.json` retains the instance count, distribution, completed status, VM/environment/data versions and MLflow timestamps. The model checksum ties this evidence to a downloaded checkpoint.

`../azure-monitor.json` contains Azure Monitor one-minute CPU and memory samples, separated by run and node. Empty or zero buckets outside short active intervals must not be treated as optimization-loop utilization. The metric definitions describe units and dimensions. These platform measurements and process RSS have different scopes.

`../azure-retail-price.json` retains the official Retail Prices API URL and the returned North Europe Linux DS2 v2 consumption row. `../azure-cost-query.json` preserves the earlier empty November 13 query. `../azure-cost-query-20261114.json` records the November 14 query and nine usage rows. `../cost-summary.json` aggregates these rows to 0.498633885439335473 USD in recorded pre-tax resource-group usage through the capture. Later usage records may update that amount. Timer-based VM cost estimates exclude provisioning/idle and supporting services and are explicitly labelled proxies.

The historical quota capture records the earlier West Europe check. Sufficient quota and permission to deploy in a region are separate checks; the final workspace is in North Europe. Subscription/tenant IDs, resource credentials and signed artifact URLs are not included in these published summaries.
