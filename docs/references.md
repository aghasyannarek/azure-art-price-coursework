# Գրականության ցանկ

Սկզբնական աշխատանքի [աղբյուր-փաստաթղթում](source/coursework-brief.md) տրված [1–6] համարակալումը պահպանվում է։ Սկզբնական ցանկը ստուգվել է 2026-11-10-ին, տվյալների և ծախսերի լրացումները՝ 2026-11-13-ին։

1. Microsoft. [Distributed GPU training guide (SDK v2)](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-train-distributed-gpu?view=azureml-api-2). Azure Machine Learning-ում PyTorch job-երի process/node configuration և environment variables։ Այս նախագծում նույն orchestration սկզբունքներն օգտագործվում են CPU/Gloo DDP-ի համար։
2. PyTorch contributors. [Getting Started with Distributed Data Parallel](https://docs.pytorch.org/tutorials/intermediate/ddp_tutorial.html), նաև [Distributed communication package](https://docs.pytorch.org/docs/stable/distributed.html). DDP-ի gradient synchronization և CPU-ի Gloo backend։
3. Li, S., et al. (2020). [PyTorch Distributed: Experiences on Accelerating Data Parallel Training](https://arxiv.org/abs/2006.15704). arXiv:2006.15704, Proceedings of the VLDB Endowment։
4. Microsoft. [Hyperparameter tuning a model (v2)](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-tune-hyperparameters?view=azureml-api-2), նաև [Sweep job YAML schema](https://learn.microsoft.com/en-us/azure/machine-learning/reference-yaml-job-sweep?view=azureml-api-2)։
5. Bergstra, J., Bengio, Y. (2012). [Random Search for Hyper-Parameter Optimization](https://www.jmlr.org/papers/v13/bergstra12a.html). Journal of Machine Learning Research, 13, 281–305։
6. Microsoft. [Log metrics, parameters, and files with MLflow](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-log-view-metrics?view=azureml-api-2)։
7. Mauer, P. (2024). [Art auction result of prints](https://doi.org/10.18150/AEQF8C). RepOD, V1. Open Data Commons Open Database License 1.0։
8. Microsoft. [Manage and optimize costs in Azure Machine Learning](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-manage-optimize-cost?view=azureml-api-2), [AmlCompute YAML schema](https://learn.microsoft.com/en-us/azure/machine-learning/reference-yaml-compute-aml?view=azureml-api-2)։
9. Mauer, P., Paszkiel, S. (2024). [Tabular Data Models for Predicting Art Auction Results](https://doi.org/10.3390/app142311006). Applied Sciences, 14(23), 11006։ Օգտագործված է EUR արժույթի և Appendix A-ի area range-ի մեկնաբանության համար։ Դիտվել է 2026-11-13-ին։ Այս նախագծի grouped split-ը և տվյալների ընտրությունը տարբերվում են հոդվածի փորձերից։

10. Microsoft. [Azure Retail Prices API](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices), [Cost Management Query API](https://learn.microsoft.com/en-us/rest/api/cost-management/query/usage?view=rest-cost-management-2025-03-01)։ Public rate-ի և billing query-ի տարբերությունը։

11. Microsoft. [Azure Machine Learning monitoring data reference](https://learn.microsoft.com/en-us/azure/machine-learning/monitor-resource-reference?view=azureml-api-2)։ CPU և memory metric-ների սահմանումները, dimensions-ը և մեկ րոպեի sampling-ը։
12. Microsoft. [Register and work with models](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-manage-models?view=azureml-api-2), [Command job YAML](https://learn.microsoft.com/en-us/azure/machine-learning/reference-yaml-job-command?view=azureml-api-2)։ Ընտրված custom model-ի գրանցում և download input-ով frozen checkpoint-ի գնահատում։

Կոդի և հրահանգների իրական կիրառելիությունը պետք է հաստատվի գրադարանների տեղադրմամբ և cloud փորձերով։ Փաստաթղթավորման հղումը ինքնին կատարված փորձի ապացույց չէ։
