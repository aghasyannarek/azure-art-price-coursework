# Փորձերի կատարում և արդյունքների հավաքում

## Նախապայմաններ

Տվյալների իրական review-ը ավարտված է, dataset asset-ը գրանցված է, Azure cluster-ը ունի երկու հանգույցի quota, իսկ սկզբնական կոդը commit է արված։ Հրամանները կատարվում են նախագծի արմատից։ Եթե փոխվում են կոդը, հատկանիշները, epochs-ը կամ պարամետրերը, պետք է նորից կատարել ամբողջ համապատասխան համեմատությունը։

## Նախնական փորձ

Azure-ում կատարել մեկ փոքր փորձ՝ մինչև ամբողջական շարքը։ Սա ստուգում է environment build-ը, data access-ը և MLflow-ը։

```bash
python tools/submit.py smoke --wait
```

Այս job-ը երկու-epoch validation-only pilot է․ test-ը չի գնահատում և չի խառնվում 30-epoch վերջնական խմբերի հետ։ Azure Studio-ում ստուգել log-երը, `outputs/model.pt`, `outputs/run.json` և MLflow metrics-ը։ Կոդի ուղղումներից հետո commit անել և նորից ստուգել։

## Մեկ և երկու հանգույցի համեմատություն

Նախապես սահմանված են seeds=42,43,44, epochs=30, global batch=128, threads=2, width=128, lr=0.001, weight decay=0.0001։ Երկու հանգույցի դեպքում յուրաքանչյուր rank-ի batch-ը 64 է։ `submit.py`-ը պահպանում է job ID-ները `reports/job-index.jsonl` ֆայլում։

```bash
python tools/submit.py baseline --seed 42 --wait
python tools/submit.py ddp --seed 42 --wait
python tools/submit.py baseline --seed 43 --wait
python tools/submit.py ddp --seed 43 --wait
python tools/submit.py baseline --seed 44 --wait
python tools/submit.py ddp --seed 44 --wait
```

`--wait`-ը պարբերաբար ցուցադրում է job-ի վիճակը։ Log-երը դիտել Azure Studio-ում։ Azure CLI 2.45.0-ի live streaming-ը այս account-ում base64 decoding սխալ է տվել, իսկ job-երն ու ավարտված artifact download-ը աշխատել են։ Յուրաքանչյուր job-ից հետո Studio-ում ստուգել, որ վիճակը `Completed` է։ Եթե job-ը ձախողվել է, պատճառը ուղղել և կատարել նույն պայմաններով կրկնություն։ Հաշվետվության մեջ պահպանել նաև ձախողման պատճառը, եթե այն ազդել է ծախսի կամ արդյունքների վրա։

## Ինչ է չափվում

| Դաշտ | Իմաստ |
|---|---|
| `process_group_setup_seconds` | DDP process group-ի պատրաստման ժամանակը՝ Python script-ի ներսում։ |
| `load_and_model_setup_seconds` | Dataset checksum, tensor loading, model և optimizer setup։ Azure input download-ը նախորդ փուլում է։ |
| `train_seconds` | Optimization epoch-ների ժամանակների գումարը՝ յուրաքանչյուր epoch-ի ամենադանդաղ rank-ով։ |
| `train_validation_loop_seconds` | Ուսուցում, validation, best checkpoint-ի ընտրություն և loop-ի logging։ |
| `script_seconds_before_artifact_upload` | Script-ի տևողությունը մինչև վերջնական artifact-ի պահպանում/վերբեռնում։ |
| `process_cpu_seconds` | Ընթացիկ training process-ի օգտագործած CPU ժամանակը։ |
| `peak_process_rss_mb` | Training process-ի առավելագույն RSS հիշողությունը Linux-ում։ Սա ամբողջ VM RAM-ը չէ։ |

Azure job metadata-ից առանձին գրանցել creation/start/end ժամանակները, environment build/pull-ը, queue-ն, provisioning-ը և input download-ը։ `train_seconds`-ը Azure-ի վճարման ժամանակը չէ։ Node allocation/idle ժամանակը և օժանդակ ծառայությունները պետք է հաշվի առնել ծախսի գնահատման մեջ։ Azure Monitor-ի պահպանված per-node ժամանակաշարերը լրացնում են process-level չափումները։ Մեկ րոպեի sampling-ը կարճ job-ի համար սահմանափակ մանրամասնություն ունի։

`run.json`-ի `ranks` բաժնում երկու-node փորձի համար պետք է լինեն rank=0, rank=1, world_size=2 և երկու տարբեր hostname։ Համեմատել նաև Azure job-ի `resources.instance_count=2` կարգավորման հետ։

## Առանձին hyperparameter որոնում

```bash
python tools/submit.py sweep --wait
```

Սա առավելագույնը 6 անկախ trial է, միաժամանակ՝ 2, յուրաքանչյուր trial՝ մեկ հանգույցով, մինչև 900 վայրկյան։ Որոնումը ընտրում է `validation_rmse`-ի նվազագույն արժեքը։ Այն DDP համեմատության մաս չէ։ Ոչ մի trial test metric չի հաշվարկում։

Հաղթող trial-ն ընտրվում է միայն validation RMSE-ով։ Գործիքը ներբեռնում է վեց trial-ը, պահպանում `models/best/selection.json`-ը, գրանցում custom model-ը և առանձին job-ով գնահատում հենց պահպանված checkpoint-ը՝ առանց կրկին ուսուցանելու։

```bash
python -m tools.finalize_model --sweep SWEEP_JOB_NAME --model-version 1
```

Կոդը և YAML-ը նախ commit անել։ Նոր հետազոտության համար օգտագործել նոր directory և model version՝ օրինակ `--model-dir models/v2 --model-version 2`։ Հանձնված `models/best/`-ը պահել որպես սկզբնական frozen selection։ Ընտրությունից հետո պարամետրերը test-ի հիման վրա չեն փոխվում։

## Ապացույցների ներբեռնում

Ավարտված scaling job-ի artifact-ները և sanitized metadata-ն հավաքել՝

```bash
python -m tools.run_experiments --collect JOB_NAME --category scaling
```

Ներբեռնված checkpoint-ներն ու ամբողջական cloud JSON-երը մնում են ignored `downloads/` պանակում։ `reports/evidence/jobs/`-ում պահպանվում են համեմատության համար անհրաժեշտ տվյալները՝ առանց subscription/tenant ID-ների և credential-ների։

Միայն վեց վերջնական scaling job-երի `run.json` ֆայլերը պետք է լինեն `downloads/scaling/`-ում՝ առանց pilot-ի և sweep-ի։

```bash
python -m tools.build_results
```

Սկրիպտը պահանջում է համընկնող dataset hash, կոդի commit, գրադարանների տարբերակներ, պարամետրեր և երեք զույգ seed։ Երկու տեղային process-ը կամ սինթետիկ տվյալները չեն ընդունվում որպես վերջնական Azure արդյունք։

## Ծախս և հանձնվող նյութեր

Azure Portal → Cost Management-ից արտահանել resource group-ի փաստացի ծախսը՝ նշելով ժամանակային պատուհանը, արժույթը և սակագինը։ Ծախսը չի հաշվվում միայն PyTorch timer-ով։ Համեմատության մեջ ցույց տալ նաև հաշվարկային մոտավոր `nodes × allocated_hours × rate`, startup/idle overhead-ը և storage/registry-ի առանձին ծախսը։ Billing տվյալները կարող են ուշանալ։

Փորձերի ավարտից հետո լրացնել երրորդ գլուխը, եզրակացությունները և `docs/STATUS.md`-ը։ Պահպանել իրական MAE/RMSE, միջին ժամանակ ± standard deviation, S=T1/T2, E=S/2, ռեսուրսային չափումները և փաստացի ծախսը։ S<1 արդյունքը նշանակում է դանդաղում և նույնպես պետք է ներկայացվի։

## Ավտոմատ շարք և վերարտադրում

Մաքուր նոր checkout-ում, տվյալներն ու Azure assets-ը պատրաստելուց հետո՝

```bash
python -m tools.run_experiments --sweep --plan reports/my-experiment-plan.json
```

Նույն plan path-ով կարելի է շարունակել ընդհատված monitoring-ը։ Ավարտված հավաքված job-երը չեն կրկնվում։ Պահոցում հանձնված `experiment-plan.json`-ը պատմական source commit ունի․ նոր revision-ի փորձերի համար ստեղծել նոր plan path և առանձին տեղային checkout, որպեսզի հին ու նոր scaling artifact-ները չխառնվեն։

## Billing-ի ուշացած տվյալների թարմացում

```bash
python -m tools.capture_cost
```

Այս read-only հարցումը թարմացնում է `reports/azure-cost-query.json`-ը։ Եթե վերադարձվել են rows, գումարել միայն նույն արժույթով `PreTaxCost` արժեքները՝ պահպանելով daily/service բաժանումը։ MonthToDate resource-group total-ը ներառում է նաև pilot-ը, sweep-ը, storage-ը և այլ ծառայություններ․ այն մեկ scaling job-ի արժեք չէ։ Վերադարձված դատարկ rows-ը չհամարել զրոյական ծախս։
