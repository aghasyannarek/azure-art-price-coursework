# 3. Փորձարարական իրականացումը և համեմատությունը

## 3.1. Մեկ և երկու իրական հանգույցով գործարկումներ

Փորձերն իրականացվել են 2026-11-13-ին Azure Machine Learning-ի `ml-art-coursework` workspace-ում՝ `northeurope` region-ում։ `art-cpu` cluster-ն օգտագործել է dedicated `Standard_DS2_v2` VM-եր՝ յուրաքանչյուրում մեկ training process և երկու CPU thread։ Environment-ը `art-price-cpu:1` է, data asset-ը՝ `art-prices:2`։ Runtime՝ Python 3.11.14, PyTorch 2.9.1+cpu, NumPy 2.2.6։ Բոլոր վեց scaling job-երը `Completed` են։

Համեմատության source commit-ը `588174c35f3c899c99e7234028f86dc3b7c65e96` է, prepared manifest-ի SHA256-ը՝ `02df7bd1609f084ed4909e1bd4acd20a6310de3756ed112a7e3b4a5724f948ec`։ Container image digest-ը պահպանված է [environment evidence-ում](../../reports/environment-image.json)։

Seeds=42,43,44 զույգերում պահպանվել են նույն train/validation/test բաժանումները, 410→128→128→1 մոդելը, AdamW optimizer-ը, lr=0.001, weight_decay=0.0001, 30 epoch-ը և global batch=128-ը։ Յուրաքանչյուր epoch-ում կատարվել է 232 update՝ 29,696 օրինակով․ վերջին 59 օրինակը երկու topology-ում էլ նույն կերպ հեռացվել է։ Test-ի բոլոր 6,236 օրինակները գնահատվել են առանց padding-ի։

Երկու-node job-երի artifact-ներում առկա են world_size=2, rank=0/1, node_rank=0/1 և երկու տարբեր hostname-ներ։ Azure configuration-ն ունի instance_count=2 և process_count_per_instance=1։ Դրանք նույն մոդելի gradient synchronization-ով իրական բաշխված ուսուցման ապացույցներն են։ Երկու-epoch validation-only pilot-ը այս աղյուսակում ներառված չէ։

| Seed | Հանգույցներ | Train վրկ | Test MAE, EUR | Test RMSE, EUR | Azure job ID |
|---:|---:|---:|---:|---:|---|
| 42 | 1 | 23.514 | 97.900 | 244.242 | `art-baseline-42-20261113-164210-475606` |
| 42 | 2 | 56.581 | 97.879 | 244.782 | `art-ddp-42-20261113-164932-020211` |
| 43 | 1 | 23.335 | 97.285 | 243.586 | `art-baseline-43-20261113-172404-613567` |
| 43 | 2 | 68.689 | 97.133 | 242.429 | `art-ddp-43-20261113-173128-226726` |
| 44 | 1 | 23.605 | 98.359 | 254.954 | `art-baseline-44-20261113-173441-625684` |
| 44 | 2 | 58.862 | 97.918 | 251.942 | `art-ddp-44-20261113-173502-602388` |

Job-երը submit են արվել մեկ frozen revision-ից։ Սահմանափակ cluster-ի scheduler-ը որոշել է queue-ի հերթականությունը․ անկախ trial-երը կարող էին զբաղեցնել մեկական ազատ հանգույց, իսկ DDP job-ին պահանջվել են միաժամանակ երկու հանգույց։ Queue-ն և node provisioning-ը optimization timer-ի մեջ չեն մտնում։

## 3.2. Առանձին պարամետրերի որոնում և frozen մոդել

Sweep `art-sweep-42-20261113-173523-415316`-ում հաջող ավարտվել են վեց անկախ մեկ-node trial-եր, առավելագույնը երկուսը միաժամանակ։ Sampling seed=42, որոնման տարածքը՝ lr ∈ {0.0003,0.001,0.003}, width ∈ {64,128,256}, weight_decay ∈ {0,0.0001,0.001}։ Յուրաքանչյուր trial կատարել է 30 epoch և պահել նվազագույն validation RMSE-ի checkpoint-ը։ Ոչ մի trial test metric չի հաշվարկել։ Պատահական ընտրանքում համակցությունները կարող են կրկնվել։

| Learning rate | Width | Weight decay | Validation RMSE, EUR | Best epoch | Trial ID |
|---:|---:|---:|---:|---:|---|
| 0.003 | 64 | 0.0001 | 329.217 | 13 | `art-sweep-42-20261113-173523-415316_3` |
| 0.003 | 128 | 0.0001 | 330.212 | 13 | `art-sweep-42-20261113-173523-415316_1` |
| 0.0003 | 256 | 0.0001 | 331.814 | 28 | `art-sweep-42-20261113-173523-415316_5` |
| 0.003 | 256 | 0.001 | 332.151 | 13 | `art-sweep-42-20261113-173523-415316_4` |
| 0.001 | 64 | 0.001 | 334.895 | 28 | `art-sweep-42-20261113-173523-415316_0` |
| 0.0003 | 64 | 0.001 | 347.530 | 30 | `art-sweep-42-20261113-173523-415316_2` |

Միայն validation RMSE-ով ընտրվել է `art-sweep-42-20261113-173523-415316_3` trial-ը՝ lr=0.003, width=64, weight_decay=0.0001։ Հաղթող validation RMSE-ն 329.217 EUR է։ Ընտրությունն ամրագրվել է `2026-11-13T17:47:06.966525+00:00` պահին՝ checkpoint SHA256 `598d811123c49e1b782cd5c47d9478f34c2a15e7b24532f27c4474755c7ad597`։ Մոդելը գրանցված է որպես `art-price-regressor:1` custom model։ Հաղթողը լավագույնն է միայն նախապես սահմանված վեց-trial որոնման մեջ։ Ելակետային scaling շարքի լավագույն validation RMSE-ն 327.692 EUR է և ավելի փոքր է․ sweep-ի ճշտության բարելավում չի պնդվում։

Առանձին `art-final-evaluation-20261113-174717-658618` job-ը բեռնել է հենց այդ checkpoint-ը, առանց վերաուսուցման, և ստացել **test MAE=101.077 EUR, RMSE=251.450 EUR, N=6,236**։ Հաշվարկները տեղային NumPy metric-ներով անկախ վերահաշվարկվել են․ hash-երը և selection-ի՝ գնահատման job-ից առաջ լինելը ստուգված են։ Test-ը օգտագործվել է ֆիքսված scaling մոդելները նկարագրելու և վերջնական հաղթողը գնահատելու համար․ այն չի օգտագործվել hyperparameter-ների ընտրության համար։

Համատեքստի համար train-ի median գինը՝ 90 EUR, որպես հաստատուն կանխատեսում նույն test-ում տալիս է MAE=123.604, RMSE=325.827 EUR։ Սա նկարագրական reference է, ոչ լրացուցիչ որոնված մոդել։ Մոդելների ընտրությունը այս test արդյունքների հիման վրա չի փոխվել։

## 3.3. Արագացում, սխալ և ռեսուրսներ

Ստորև նշված է միջինը ± sample standard deviation՝ յուրաքանչյուր topology-ի երեք seed-ի համար։ Սա confidence interval չէ․ երեք դիտարկումը բավարար չէ լայն վիճակագրական ընդհանրացման համար։

| Հանգույցներ | Optimization վրկ | Test MAE, EUR | Test RMSE, EUR |
|---:|---:|---:|---:|
| 1 | 23.48 ± 0.14 | 97.85 ± 0.54 | 247.59 ± 6.38 |
| 2 | 61.38 ± 6.43 | 97.64 ± 0.44 | 246.38 ± 4.95 |

**S=mean(T1)/mean(T2)=0.3826, E=S/2=0.1913 (19.13%)։** Այս workload-ի դեպքում երկու-node DDP-ն դանդաղ է՝ ժամանակի հարաբերությունը T2/T1=2.61։ Սա փոքր CPU մոդելի այս կոնֆիգուրացիայի արդյունքն է։ Հաղորդակցումն ու synchronization-ը հնարավոր բացատրություններ են, սակայն դրանց առանձին ժամանակային profiling չի կատարվել։

![Միջին optimization time-ը և երեք կրկնությունների SD-ն](../../reports/figures/training-time.png)

Նկար 1․ 30 epoch, նույն global batch և երեք matched seed։ Կետերը առանձին դիտարկումներն են, սյուները՝ միջին ± sample SD։ Azure startup-ը բացառված է։

![Նույն test հավաքածուի սխալը](../../reports/figures/prediction-error.png)

Նկար 2․ MAE/RMSE՝ EUR-ով, նույն 6,236 test lot-ում։ Error bar-երը երեք կրկնությունների sample SD-ն են։

| Հանգույցներ | Train+validation loop, վրկ | Script մինչև upload, վրկ | MLflow interval, վրկ | Rank CPU գումար, CPU-վրկ | Առավելագույն rank RSS, MiB |
|---:|---:|---:|---:|---:|---:|
| 1 | 34.43 ± 1.48 | 39.16 ± 1.52 | 162.06 ± 89.05 | 52.15 ± 0.17 | 504.91 ± 0.69 |
| 2 | 74.57 ± 6.42 | 79.53 ± 6.41 | 202.66 ± 88.23 | 157.91 ± 7.23 | 505.32 ± 0.87 |

CPU-վայրկյանները process-ի user+system ժամանակի գումարն են։ RSS-ը յուրաքանչյուր job-ի training rank-երի peak-երից առավելագույնն է․ այն ամբողջ VM RAM-ը կամ երկու հանգույցների միաժամանակյա RAM գումարը չէ։ MLflow interval-ը հարթակի գրանցած start/end տարբերությունն է, ոչ invoice-ի allocated hours-ը։ [Azure Monitor time series](../../reports/azure-monitor.json)-ում պահպանված են per-node CPU և memory samples։ Sampling-ը մեկ րոպե է, հետևաբար կարճ training-ի համար որոշ CPU շարքեր ունեն միայն զրո կամ շատ քիչ արժեքներ․ դրանցից optimization-ի միջին utilization չի եզրակացվում [11]։

## 3.4. Ծախս և գործնական սահմանափակումներ

Azure Retail Prices API-ից 2026-11-13-ին ստացված Linux `Standard_DS2_v2` public rate-ը `northeurope`-ում **0.132 USD/node-hour** է [10]։ Վեց scaling job-երի optimization timer-ով `Σ(nodes×seconds)/3600×rate` proxy-ն 0.01609 USD է, իսկ MLflow գրանցված interval-ներով VM-only proxy-ն՝ 0.06241 USD։ Սրանք invoice չեն և ամբողջ նախագծի արժեքը չեն ներկայացնում։

Provisioning-ը, queue-ի ընթացքում հատկացված ռեսուրսը, idle VM-երը, environment build-ը, pilot-ը, sweep-ը, վերջնական evaluation-ը, storage-ը և container registry-ն այդ proxy-ներում ամբողջությամբ ներառված չեն։ Batch-ի ընթացքում idle timeout-ը 120-ից ժամանակավորապես դարձվել է 900 վրկ՝ կրկնվող cold start-երը նվազեցնելու համար, min=0/max=2 պայմանը պահպանելով։ Փորձերի ավարտից հետո այն վերադարձվել է 120 վրկ։ Վերջնական live ստուգմամբ currentNodeCount=0 և targetNodeCount=0 են՝ [compute snapshot](../../reports/compute-final-state.json)։

[Cost Management query](../../reports/azure-cost-query.json)-ը resource group-ի MonthToDate ActualCost հարցման պահին billing rows չի վերադարձրել։ Փաստացի billed total-ը դեռ անհասանելի է և զրո չի հայտարարվում։ Հանձնվող արժեքային գնահատումը սահմանափակվում է ստուգված public rate-ով, հստակ սահմանված VM-only proxy-ներով և այս բացահայտմամբ։ Billing-ի թարմացումից հետո պետք է լրացնել իրական daily service totals-ը։

Տվյալների ընտրանքը վերաբերում է մեկ հարթակի տպագրական աճուրդներին և չունի ամբողջ արվեստի շուկայի ներկայացուցչականություն։ Artist/title alias-ները, generic վերնագրերի overgrouping-ը, missing մետատվյալները և outer-area proxy-ն կարող են ազդել սխալի վրա։ Grouped split-ը ժամանակագրական holdout չէ․ ապագա շուկայական գների վրա նույն ճշտությունը չի հաստատվել։ Վեց random trial-ը ամբողջ որոնման տարածքի optimum չի երաշխավորում։

## 3.5. Ապացույցների վերարտադրում

Հիմնական հիմքերը՝ [scaling summary](../../reports/scaling-summary.json), [CSV](../../reports/scaling-runs.csv), [trial-երի ամբողջ ցանկ](../../reports/sweep-results.json), [final evaluation](../../reports/final-evaluation.json), [անկախ վերահաշվարկ](../../reports/result-verification.json) և [job artifact-ներ](../../reports/evidence/jobs/)։ `tools/build_results.py`-ը վերահաշվարկում է համեմատությունն ու գծապատկերները։ `tools/verify_results.py`-ը վերահաշվարկում է վերջնական սխալները։ Մոդելի encoder-ը, manifest-ը և selection-ը հասանելի են `models/best/`-ում։
