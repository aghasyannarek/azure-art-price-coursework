# Azure միջավայրի ստեղծում

Հրամանները կատարել նախագծի արմատից՝ սովորական տեղային terminal-ում, որտեղ հասանելի է ինտերնետը։ Օգտատիրոջ terminal-ից login-ը հաջող է, subscription-ը Enabled է, ML provider-ը Registered է։ Առաջին quota հարցումը վերադարձրել է `SubscriptionNotFoundError`, իսկ provider registration-ից հետո նախնական matcher-ը quota entries չի ճանաչել։ Սա զրոյական quota-ի ապացույց չէ․ անհրաժեշտ է դիտել փաստացի վերադարձված entries-ը։

## Մուտք և բյուջե

```bash
az login
az account list --query '[].{name:name,isDefault:isDefault,state:state}' -o table
az extension add --name ml --upgrade
```

Եթե կան մի քանի subscription, `az account set --subscription 'SUBSCRIPTION_NAME'` հրամանով ընտրել կրեդիտ ունեցողը։ Subscription ID/token պետք չէ տեղադրել GitHub-ում։

Նոր subscription-ի համար նախ ստուգել ծառայության գրանցումը։ Եթե Azure ML quota service-ը վերադարձնում է `SubscriptionNotFoundError` կամ «not found in Quota service», դա ինքնին զրոյական quota չի նշանակում։ Սկզբում կատարել՝

```bash
az provider register --namespace Microsoft.MachineLearningServices --wait
az provider register --namespace Microsoft.Quota --wait
```

Սրանք provider registration հրամաններ են․ VM/cluster չեն ստեղծում։ Գրանցման ավարտից հետո կրկնել preflight-ը։ Գործիքը նախ ստուգում է ML provider-ի registration state-ը և միայն Registered դեպքում հարցնում quota-ն։ Եթե գրանցված provider-ների դեպքում նույն quota-service սխալը պահպանվում է, դիմել Azure support՝ ML quota-service onboarding-ի համար՝ նշելով region-ը և երկու-node CPU փորձի համար անհրաժեշտ 4 regional / 4 DSv2-family dedicated vCPU պահանջը։ Քանի դեռ սա չի լուծվել, quota-ի բավարար լինելը չի պնդվում։

Հիմք՝ Microsoft-ի [resource-provider registration ուղեցույց](https://learn.microsoft.com/en-us/azure/azure-resource-manager/troubleshooting/error-register-resource-provider) և [Azure ML quota ուղեցույց](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-manage-quotas?view=azureml-api-2)։ Registration-ը հնարավոր պատճառի ստուգում է, ոչ տվյալ quota-service սխալի հաստատված լուծում։

Մինչև workspace ստեղծելը dedicated AML quota-ն ստուգել read-only REST հարցումով՝

```bash
python tools/azure_preflight.py --region westeurope
```

Այս գործիքը workspace չի պահանջում և ռեսուրս չի ստեղծում։ Այն ցույց է տալիս regional և DSv2 family հասանելի core-երը՝ առանց subscription ID-ն տպելու։ Երկու `Standard_DS2_v2` հանգույցի համար երկու սահմաններում էլ պետք է լինի առնվազն 4 ազատ vCPU։ Հիմք՝ [AML Usages API](https://learn.microsoft.com/en-us/rest/api/azureml/usages/list?view=rest-azureml-2025-12-01)։

Եթե ցուցադրվում է դատարկ `quota` կամ չճանաչված entry, կատարել diagnostic տարբերակը՝

```bash
python tools/azure_preflight.py --region westeurope --diagnose
```

Այն ցույց է տալիս վերադարձված entry-ների ընդհանուր քանակը, names/types/limits/usage-ը և պահպանում `reports/azure-quota-check.json`-ում՝ առանց resource ID-ների։ Գործիքը հետևում է quota pagination-ին և չի խառնում workspace/low-priority սահմանները subscription dedicated quota-ի հետ։ Անծանոթ label-ի կամ իրական դատարկ պատասխանի դեպքում վիճակը `unresolved` է, ոչ զրո։ Եթե service-ը գրանցումից հետո վերադարձնում է 0 entry, հետագայում կրկնել․ շարունակական դատարկ պատասխանը պետք է լուծել Azure ML quota support-ի միջոցով։

Azure Portal → Cost Management + Billing բաժնում ստուգել կրեդիտի մնացորդը և ավարտի ամսաթիվը։ Cost Management → Budgets բաժնում ստեղծել, օրինակ, $25 ամսական ծախսի alert՝ 50%, 80%, 100% շեմերով։ Alert-ը միայն ծանուցում է, ոչ hard cap։ Բոլոր իրական սակագները ստուգել ընտրված region-ի համար [Azure pricing](https://azure.microsoft.com/en-us/pricing/details/machine-learning/) էջում։

## Region և quota

Ստորև `westeurope`-ը մեկնարկային օրինակ է, ոչ տվյալ subscription-ում հաստատված հասանելիություն։ Ընտրել մեկ region ամբողջ նախագծի համար։ Azure Machine Learning Studio-ի quota էջում ստուգել **dedicated AML CPU quota**-ն և `Standard_DS2_v2` չափի հասանելիությունը։ Երկու նման 2-vCPU հանգույցի համար անհրաժեշտ է առնվազն 4 dedicated AML CPU core։ Ընդհանուր VM quota-ն կարող է տարբերվել AML quota-ից։

```bash
az ml compute list-sizes --location westeurope -o table
```

Եթե quota-ն բավարար չէ, խնդրել ավելացում կամ ընտրել region/չափ, որտեղ թույլատրված են առնվազն երկու միատեսակ CPU հանգույց։ Բոլոր համեմատվող փորձերն անել նույն VM տեսակի վրա։ Եթե երկու հանգույցը չի թույլատրվում, դա տեխնիկական արգելք է, որը պետք է լուծել․ երկու տեղային գործընթացը չի փոխարինում պահանջվող բազմահանգույց Azure փորձին։

## Workspace և cluster

Այս հրամանները ստեղծում են վճարովի ծառայությունների ռեսուրսներ։ Նախ ստուգել budget-ը, region-ը և quota-ն։

```bash
az group create --name rg-art-coursework --location westeurope
az ml workspace create --name ml-art-coursework --resource-group rg-art-coursework --location westeurope
az configure --defaults group=rg-art-coursework workspace=ml-art-coursework
az ml compute create --file azure/compute.yaml
az ml environment create --file azure/environment.yaml
```

`azure/compute.yaml`-ում min=0, max=2, idle timeout=120 վայրկյան։ Դրանք նվազեցնում են ծախսը, սակայն չեն սահմանում ողջ subscription-ի hard cap։ Workspace-ի storage-ը, registry-ը և monitoring-ը կարող են վճար ունենալ նաև compute=0 ժամանակ։ Անհրաժեշտ չէ ստեղծել մշտապես միացված compute instance կամ online endpoint այս աշխատանքի համար։

Environment-ը հղվում է կոնկրետ գրադարանների տարբերակներին և Python 3.11.14-ին։ Բազային container-ի `latest` tag-ը փոփոխական է․ առաջին հաջող կառուցումից հետո պահպանել resolved image URI/digest-ը Azure job/environment JSON-ի հետ։ Վերջնական փորձերի համար ցանկալի է `azure/environment.yaml`-ում ամրագրել այդ digest-ը և գրանցել նոր environment version՝ թարմացնելով երեք job ֆայլերի հղումները։ `pip-freeze.txt`-ը պահպանվում է յուրաքանչյուր փորձի արդյունքներում։

## Տվյալների գրանցում

Միայն իրական dataset-ի և արժույթի ստուգումից հետո՝

```bash
az ml data create --file azure/data.yaml
az ml compute show --name art-cpu -o json
```

Գրանցվում է `art-prices` անունով 2-րդ տարբերակը՝ տեղային `data/prepared/artworks-v2` պանակից։ Նոր տվյալների դեպքում փոխել data asset version-ը և job-երի հղումները։ Պահպանել `manifest.json`-ը հաշվետվության ապացույցների հետ։

## Ավարտից հետո

Machine Learning Studio → Compute → Compute clusters էջում ստուգել, որ idle cluster-ը նվազել է զրոյի։ Ակտիվ job-ը չեղարկելու համար՝

```bash
az ml job cancel --name JOB_NAME
```

Բոլոր մոդելները, logs-ը և արդյունքները ներբեռնելուց հետո առանձին նախագծի resource group-ը կարելի է հեռացնել․ **հետևյալ հրամանը ջնջում է դրա բոլոր ռեսուրսները**։ Նախ ստուգել անունը և backup-ը։

```bash
az group delete --name rg-art-coursework
```

Պաշտոնական հիմք՝ [ծախսերի կառավարում](https://learn.microsoft.com/en-us/azure/machine-learning/how-to-manage-optimize-cost?view=azureml-api-2), [cluster YAML](https://learn.microsoft.com/en-us/azure/machine-learning/reference-yaml-compute-aml?view=azureml-api-2)։
