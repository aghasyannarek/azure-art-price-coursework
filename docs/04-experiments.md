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

`--wait`-ը ցուցադրում է log-երը։ Յուրաքանչյուր job-ից հետո Studio-ում ստուգել, որ վիճակը `Completed` է։ Եթե job-ը ձախողվել է, պատճառը ուղղել և կատարել նույն պայմաններով կրկնություն։ Հաշվետվության մեջ պահպանել նաև ձախողման պատճառը, եթե այն ազդել է ծախսի կամ արդյունքների վրա։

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

Azure job metadata-ից առանձին գրանցել creation/start/end ժամանակները, environment build/pull-ը, queue-ն, provisioning-ը և input download-ը։ `train_seconds`-ը Azure-ի վճարման ժամանակը չէ։ Node allocation/idle ժամանակը և օժանդակ ծառայությունները պետք է հաշվի առնել ծախսի գնահատման մեջ։ CPU/RAM Studio monitoring screenshot-երը լրացնում են process-level չափումները։

`run.json`-ի `ranks` բաժնում երկու-node փորձի համար պետք է լինեն rank=0, rank=1, world_size=2 և երկու տարբեր hostname։ Համեմատել նաև Azure job-ի `resources.instance_count=2` կարգավորման հետ։

## Առանձին hyperparameter որոնում

```bash
python tools/submit.py sweep --wait
```

Սա առավելագույնը 6 անկախ trial է, միաժամանակ՝ 2, յուրաքանչյուր trial՝ մեկ հանգույցով, մինչև 900 վայրկյան։ Որոնումը ընտրում է `validation_rmse`-ի նվազագույն արժեքը։ Այն DDP համեմատության մաս չէ։ Ոչ մի trial test metric չի հաշվարկում։

Studio-ում գրանցել հաղթող trial-ի job ID-ն, `learning_rate`, `width`, `weight_decay` և validation արդյունքը։ Հաղթող կարգավորումը ամրագրելուց հետո մեկ վերջնական test գնահատման համար ստեղծել baseline YAML-ի առանձին տարբերակ՝ համապատասխան արժեքներով և `--evaluate-test`-ով։ Այդ գնահատումից հետո hyperparameter-ները test-ի հիման վրա չեն փոխվում։ Հաղթող մոդելի հետագա scaling հետազոտությունը նոր matched փորձերի շարք է։

## Ապացույցների ներբեռնում

Յուրաքանչյուր հաջող scaling job-ի համար `JOB_NAME`-ը փոխարինել իրական անունով՝

```bash
mkdir -p reports/evidence
az ml job show --name JOB_NAME -o json > reports/evidence/JOB_NAME-job.json
az ml job download --name JOB_NAME --all --download-path downloads/scaling/JOB_NAME
```

JSON-ը մինչև GitHub ուղարկելը դիտել և հեռացնել subscription/user նույնացուցիչները կամ ժամանակավոր SAS query պարամետրերը, եթե կան։ Պահպանել job ID-ն, VM տեսակը, node/process count-ը, status-ը և ժամանակները։ Մոդելի ամբողջական `.pt` ֆայլը պահել Azure-ում կամ առանձին artifact-ում, իսկ հաշվետվությունում նշել աղբյուրը և hash-ը։ `downloads/`-ը Git-ում բացառված է։

Միայն վեց վերջնական scaling job-երի `run.json` ֆայլերը պետք է լինեն `downloads/scaling/`-ում՝ առանց pilot-ի և sweep-ի։

```bash
python tools/compare.py --runs downloads/scaling --output reports/comparison.md
```

Սկրիպտը պահանջում է համընկնող dataset hash, կոդի commit, գրադարանների տարբերակներ, պարամետրեր և երեք զույգ seed։ Երկու տեղային process-ը կամ սինթետիկ տվյալները չեն ընդունվում որպես վերջնական Azure արդյունք։

## Ծախս և հանձնվող նյութեր

Azure Portal → Cost Management-ից արտահանել resource group-ի փաստացի ծախսը՝ նշելով ժամանակային պատուհանը, արժույթը և սակագինը։ Ծախսը չի հաշվվում միայն PyTorch timer-ով։ Համեմատության մեջ ցույց տալ նաև հաշվարկային մոտավոր `nodes × allocated_hours × rate`, startup/idle overhead-ը և storage/registry-ի առանձին ծախսը։ Billing տվյալները կարող են ուշանալ։

Փորձերի ավարտից հետո լրացնել երրորդ գլուխը, եզրակացությունները և `docs/STATUS.md`-ը։ Պահպանել իրական MAE/RMSE, միջին ժամանակ ± standard deviation, S=T1/T2, E=S/2, ռեսուրսային չափումները և փաստացի ծախսը։ S<1 արդյունքը նշանակում է դանդաղում և նույնպես պետք է ներկայացվի։
