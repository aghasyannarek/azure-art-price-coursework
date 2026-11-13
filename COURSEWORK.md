# ԿՈՒՐՍԱՅԻՆ ԱՇԽԱՏԱՆՔ

## Արվեստի գործերի գների կանխատեսման մոդելների բաշխված ուսուցման և օպտիմալացման համակարգի մշակում Azure Cloud-ում

Ուսանող՝ **Նարեկ Աղասյան**

Փորձերի ամսաթիվ՝ **13 նոյեմբերի 2026 թ. (UTC)**

[Ծրագրային պահոց](https://github.com/aghasyannarek/azure-art-price-coursework) · [Սկզբնական առաջադրանք](docs/source/coursework-brief.md) · [Չափումների ամփոփում](reports/experiment-results.md)

Բովանդակություն՝ ներածություն, բաշխված ուսուցման հիմքերը, համակարգի նախագծում, փորձերի համեմատություն, եզրակացություններ, աղբյուրներ և գործարկման հավելված։

# Ներածություն

Արվեստի գործերի գների կանխատեսումը ռեգրեսիոն խնդիր է, որտեղ դիտարկվող գինը կախված է հեղինակից, ստեղծագործության տեխնիկայից, չափերից, ստեղծման տարեթվից, վիճակից և շուկայական միջավայրից։ Գործերի եզակիությունը և գների մեծ տատանումները դժվարացնում են ընդհանրացվող մոդելի կառուցումը։ Հետևաբար կարևոր է կանխատեսման սխալը գնահատել տվյալների այնպիսի բաժանմամբ, որը կանխում է նույն գործի կրկնվող գրառումների հայտնվելը ուսուցման և թեստավորման տարբեր մասերում։

Մոդելների մշակումն ընդգրկում է ոչ միայն մեկ ուսուցում, այլ նաև տվյալների նախապատրաստման, տարբեր պարամետրերի փորձարկման և արդյունքների պահպանման կրկնվող գործընթաց։ Ամպային հաշվարկային ռեսուրսները կարող են այդ գործընթացը կազմակերպել մի քանի հանգույցով։ Սակայն հավելյալ ռեսուրսի օգտագործումն ինքնաբերաբար չի նշանակում արագացում․ տվյալների փոխանցումը և գործընթացների համաժամացումը նույնպես ժամանակ են պահանջում։

Աշխատանքի նպատակն է նախագծել և իրականացնել Azure Machine Learning միջավայրում արվեստի գործերի մետատվյալներից գին կանխատեսող մոդելի վերարտադրելի ուսուցման համակարգ։ Հետազոտության հիմնական հարցն է՝ ընտրված տվյալների և փոքր նեյրոնային ցանցի դեպքում երկու նույնատիպ CPU հանգույցով բաշխված ուսուցումը ինչպե՞ս է փոխում ժամանակը, կանխատեսման սխալը և ռեսուրսային ծախսը մեկ հանգույցի համեմատ։

Նպատակին հասնելու համար սահմանվում են հետևյալ խնդիրները․ ընտրել հասանելի և լիցենզավորված գնային dataset, ամրագրել տվյալների բաժանումն ու հատկանիշները, իրականացնել մեկ հանգույցի ելակետ, ավելացնել PyTorch DistributedDataParallel մեխանիզմը, առանձին կազմակերպել սահմանափակ պատահական hyperparameter որոնում և պահպանել չափումներն ու մոդելի ֆայլերը MLflow-ում։

Աշխատանքի շրջանակը ներառում է մետատվյալների վրա հիմնված ռեգրեսիոն ցանց և CPU հաշվարկներ։ Այն չի նպատակադրում արվեստի ընդհանուր շուկայի լիարժեք գնահատում կամ պատկերային մեծ մոդելի կառուցում։ Առաջարկվող dataset-ը վերաբերում է տպագրական արվեստի աճուրդների ընտրանքին [7]։ Արժույթի, չափերի և նույնականացման իրական սահմանափակումները պետք է ամրագրվեն տվյալների ստուգման հաշվետվությունում։

Աշխատանքը ներկայացնում է տվյալների պատրաստման, իրական Azure գործարկումների և պահպանված artifact-ների վրա հիմնված չափումների վերարտադրելի ընթացակարգը։ [Աղբյուրներ](docs/references.md)։


---

# 1. Բաշխված ուսուցման և օպտիմալացման հիմքերը

## 1.1. Գների կանխատեսման հաշվարկային խնդիրը

Յուրաքանչյուր դիտարկում ներկայացվում է `x` մետատվյալների վեկտորով և `y>0` վաճառքի գնով։ Մոդելը կառուցում է `fθ(x)` համապատասխանեցումը։ Տվյալ նախագծում ցանցը կանխատեսում է `log(1+y)` մեծությունը, իսկ ուսուցման կորուստը այդ տարածքում միջին քառակուսային սխալն է։ Սա նվազեցնում է շատ մեծ գների ազդեցությունը ուսուցման ընթացքում, սակայն չի վերացնում ընտրանքի և տվյալների որակի սահմանափակումները։

Վերջնական կանխատեսումը հաշվվում է `max(0, exp(fθ(x))−1)` ձևով։ MAE և RMSE չափանիշները հաշվվում են սկզբնական գնի միավորներով՝

`MAE = Σ|ŷi−yi| / N`

`RMSE = sqrt(Σ(ŷi−yi)² / N)`։

MAE-ն արտահայտում է բացարձակ շեղման միջին չափը, իսկ RMSE-ն ավելի մեծ կշիռ է տալիս մեծ սխալներին։ Երկու չափանիշներն էլ կախված են տվյալների ընտրանքից և արժույթից։ Տարբեր արժույթներով կամ այլ test հավաքածուով ստացված թվերը ուղղակիորեն համեմատելի չեն։

## 1.2. Տվյալներով զուգահեռ ուսուցում և անկախ փորձեր

Տվյալներով զուգահեռ ուսուցման դեպքում յուրաքանչյուր գործընթաց ունի նույն մոդելի պատճենը և մշակում է նույն ընդհանուր batch-ի տարբեր մասը։ DDP-ն gradient-ների համաժամացմամբ պահպանում է համատեղ թարմացումը [2,3]։ Այս նախագծում գործընթացները յուրաքանչյուր հանգույցում մեկական են և հաղորդակցվում են Gloo backend-ով։

Մեկ հանգույցում ընդհանուր batch-ը 128 օրինակ է, իսկ երկու հանգույցում յուրաքանչյուր rank մշակում է 64 օրինակ։ Քանի որ տեղային batch-երը նույն չափն ունեն, տեղային միջին gradient-ների միջինը համապատասխանում է ընդհանուր batch-ի միջին gradient-ին՝ հաշվի առնելով թվային կլորացման տարբերությունները։ Նույն shuffle-ի և քայլերի քանակի պահպանումը թույլ է տալիս համեմատել նույն հաշվարկային աշխատանքը։

Hyperparameter sweep-ի դեպքում գործընթացներն ուսուցանում են անկախ մոդելներ՝ տարբեր learning rate, լայնություն կամ regularization արժեքներով։ Այդ փորձերի gradient-ները միմյանց հետ չեն համաժամացվում։ Ուստի sweep-ի զուգահեռացումը և մեկ մոդելի DDP ուսուցումը տարբեր մեխանիզմներ են։ Այս աշխատանքում դրանք իրականացվում և գնահատվում են առանձին [1,4]։

## 1.3. Azure Machine Learning և վերարտադրելիություն

Azure job-ը սահմանում է կոդը, input տվյալները, runtime միջավայրը, compute target-ը և հանգույցների քանակը։ Versioned data asset-ը և environment-ը օգնում են նույն փորձի կարգավորումները պահպանել։ MLflow-ում գրանցվում են պարամետրերը, չափումները և ֆայլերը [6]։

Վերարտադրելիության համար միայն seed-ը բավարար չէ։ Պետք է պահպանել dataset hash-ը, խմբային բաժանումը, train-ով fitted feature encoder-ը, կոդի commit-ը և գրադարանների իրական տարբերակները։ Մեքենաների տարբերությունը, գրադարանների փոփոխությունը կամ լողացող կետի reduction-ի հերթականությունը կարող են փոքր տարբերություններ առաջացնել։

Արագացումը գնահատվում է `S=T1/T2`, արդյունավետությունը՝ `E=S/2` բանաձևերով՝ երկու նույնատիպ հանգույցի համար։ Եթե հաղորդակցման և համաժամացման ժամանակը գերազանցում է տեղային հաշվարկի խնայողությունը, կարող է ստացվել `S<1`։ Փոքր մոդելի դեպքում այդ ելքը հնարավոր է և նախապես չի բացառվում։ [Աղբյուրներ](docs/references.md)։


---

# 2. Ուսուցման համակարգի նախագծումը

## 2.1. Տվյալների բաժանումը և ելակետային մոդելը

Համակարգի ընթացքը հետևյալն է․ սկզբնական workbook → տվյալների ստուգում և normalization → ֆիքսված խմբային բաժանում → train-ով feature fitting → versioned Azure data asset → ուսուցման job → MLflow և պահպանված մոդել → համեմատական հաշվետվություն։

Թվային հատկանիշներն են ստեղծման տարեթիվը և սկզբնաղբյուրի մակերեսը։ Բացակայող թվերը փոխարինվում են train median-ով, ապա կատարվում է train mean/standard deviation նորմալացում։ Ավելացվում են բացակայության ցուցիչներ։ Կատեգորիաներն են հեղինակը, տեխնիկան, ստորագրությունը և վիճակը։ Դրանք ներկայացվում են train vocabulary-ի one-hot encoding-ով, իսկ չտեսնված արժեքները գնում են unknown bucket։

Գինը չի օգտագործվում որպես հատկանիշ։ Նույն կերպ չեն օգտագործվում վաճառքից հետո հայտնի կամ գնի վրա հիմնված այլ դաշտեր։ Adapter-ը նույն lot-ի հակասող գներով snapshots-ը բացառում է, իսկ մնացած կրկնվող snapshots-ից պահում է առավել ամբողջական գրառումը։ Artist/title, canonical lot ID և image ID կապերի transitive միավորմամբ կազմվում են խմբեր։ Alias-ների մնացորդային տարբերությունները և ընդհանուր վերնագրերի չափազանց մեծ խմբերը շարունակում են սահմանափակում լինել։

Իրական workbook-ի 60,060 գրառումից պահպանվել են 42,246 print-auction lot և 23,525 խումբ։ Արժույթը EUR է՝ ուղեկցող հոդվածի հիման վրա։ Չափերից ստացվող outer-area proxy-ն հաշվվում է երկու ամենամեծ axes-ով, cm² միավորով․ 10–10,000 cm² միջակայքից դուրս արժեքը դառնում է missing։ Նշված սահմանները վերցված են dataset-ի հոդվածից [9]։ Վերջնական մոդելի 410 մուտքային հատկանիշների encoder-ը fitted է միայն train մասով։ Մանրամասները և ռիսկերը՝ [տվյալների review-ում](reports/data-review.md)։

Խմբերը բաժանվում են 70% train, 15% validation, 15% test հարաբերությամբ՝ seed=42։ Դրանք պահպանվում են նախքան մոդելների փորձերը և չեն փոխվում seed=43/44 ուսուցման կրկնությունների ժամանակ։ Յուրաքանչյուր prepared file-ի SHA256 hash-ը պահպանվում է manifest-ում։

Մոդելն ունի երկու թաքնված Linear/ReLU շերտ և մեկ ելք։ Ելակետային լայնությունը 128 է, optimizer-ը AdamW, learning rate-ը 0.001, weight decay-ը 0.0001։ Ուսուցումը կատարում է 30 epoch՝ համեմատության համար ֆիքսված աշխատանք ապահովելու նպատակով։ Պահպանվում է նվազագույն validation RMSE ունեցող checkpoint-ը։

## 2.2. PyTorch DDP բաշխումը և համաժամացումը

```mermaid
flowchart LR
    D[Versioned data and fixed grouped splits] --> A[Node 1: rank 0, batch 64]
    D --> B[Node 2: rank 1, batch 64]
    A <-->|Gradient all-reduce| B
    A --> C[Global validation metrics and checkpoint]
    B --> C
    C --> M[MLflow and saved artifacts]
```

Azure-ում մեկ և երկու հանգույցի job-երը նույն code, environment և dataset reference-ներն ունեն։ Միակ հաշվարկային տարբերությունը `resources.instance_count`-ն է։ Յուրաքանչյուր հանգույցում գործարկվում է մեկ process։ Azure-ն փոխանցում է rank/world size և master հասցեի փոփոխականները, որոնցով ստեղծվում է process group-ը [1]։

Յուրաքանչյուր epoch-ի սկզբում ստեղծվում է մեկ համընդհանուր shuffle՝ `seed+epoch` սկզբնարժեքով։ Յուրաքանչյուր global batch-ից rank-ը ստանում է իր հավասար մասը։ Չլրացած վերջին global batch-ը հեռացվում է երկու topology-ների համար նույն կերպ։ Հեռացված օրինակների քանակը պահպանվում է արդյունքներում։ Սա կանխում է training sampler-ի padding-ից առաջացող տարբերությունը։

Validation/test օրինակները բաժանվում են rank-ի քայլով՝ առանց լրացուցիչ կրկնօրինակների։ Յուրաքանչյուր rank հաշվարկում է բացարձակ սխալների գումարը, քառակուսային սխալների գումարը և քանակը։ All-reduce-ից հետո metric-ը ստացվում է ամբողջ հավաքածուի գումարներից, ոչ rank-երի միջինների չկշռված միջինից։ Գնահատման ընդհանուր քանակը ստուգվում է dataset-ի իրական քանակի նկատմամբ։

Գնահատումն աշխատում է unwrapped մոդելով, որպեսզի rank-երի տարբեր evaluation batch count-երը DDP forward collective չպահանջեն։ Վերջնական checkpoint-ը և ընդհանուր արդյունքները գրում է միայն rank=0 գործընթացը։ Log-երում և `run.json`-ում պահպանվում են rank-ը, world size-ը, hostname-ը և node rank-ը։

## 2.3. Որոնում և MLflow գրանցում

Պատահական որոնման տարածքն է learning rate ∈ {0.0003, 0.001, 0.003}, width ∈ {64, 128, 256}, weight decay ∈ {0, 0.0001, 0.001}։ Փորձարկվում է առավելագույնը վեց պատահական համակցություն՝ միաժամանակ երկու անկախ մեկ-node trial-ով։ Սա ծախսով սահմանափակ որոնում է և ամբողջ տարածքի լավագույն կարգավորման երաշխիք չի տալիս [4,5]։

Ընտրության չափանիշը validation RMSE-ն է։ Sweep trial-երը test հավաքածու չեն գնահատում։ Հաղթող կարգավորումն ամրագրելուց հետո կատարվում է առանձին վերջնական գնահատում։

MLflow-ում գրանցվում են պարամետրերը, epoch-ների validation չափումները, տվյալների hash-ը, ծրագրային տարբերակները և մոդելի ֆայլերը։ Առանձին `run.json`-ը թույլ է տալիս համեմատությունը վերարտադրել նաև ներբեռնված artifact-ներից։ CPU ժամանակը և process RSS-ը պահպանվում են յուրաքանչյուր rank-ի համար։ Դրանք process-level չափումներ են և չեն ներկայացնում ամբողջ VM-ի CPU utilization-ը կամ օգտագործված RAM-ը։ Azure job metadata-ն լրացնում է հաշվարկային կոնֆիգուրացիայի ապացույցը։ [Աղբյուրներ](docs/references.md)։


---

# 3. Փորձարարական իրականացումը և համեմատությունը

## 3.1. Մեկ և երկու իրական հանգույցով գործարկումներ

Փորձերն իրականացվել են 2026-11-13-ին Azure Machine Learning-ի `ml-art-coursework` workspace-ում՝ `northeurope` region-ում։ `art-cpu` cluster-ն օգտագործել է dedicated `Standard_DS2_v2` VM-եր՝ յուրաքանչյուրում մեկ training process և երկու CPU thread։ Environment-ը `art-price-cpu:1` է, data asset-ը՝ `art-prices:2`։ Runtime՝ Python 3.11.14, PyTorch 2.9.1+cpu, NumPy 2.2.6։ Բոլոր վեց scaling job-երը `Completed` են։

Համեմատության source commit-ը `588174c35f3c899c99e7234028f86dc3b7c65e96` է, prepared manifest-ի SHA256-ը՝ `02df7bd1609f084ed4909e1bd4acd20a6310de3756ed112a7e3b4a5724f948ec`։ Container image digest-ը պահպանված է [environment evidence-ում](reports/environment-image.json)։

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

![Միջին optimization time-ը և երեք կրկնությունների SD-ն](reports/figures/training-time.png)

Նկար 1․ 30 epoch, նույն global batch և երեք matched seed։ Կետերը առանձին դիտարկումներն են, սյուները՝ միջին ± sample SD։ Azure startup-ը բացառված է։

![Նույն test հավաքածուի սխալը](reports/figures/prediction-error.png)

Նկար 2․ MAE/RMSE՝ EUR-ով, նույն 6,236 test lot-ում։ Error bar-երը երեք կրկնությունների sample SD-ն են։

| Հանգույցներ | Train+validation loop, վրկ | Script մինչև upload, վրկ | MLflow interval, վրկ | Rank CPU գումար, CPU-վրկ | Առավելագույն rank RSS, MiB |
|---:|---:|---:|---:|---:|---:|
| 1 | 34.43 ± 1.48 | 39.16 ± 1.52 | 162.06 ± 89.05 | 52.15 ± 0.17 | 504.91 ± 0.69 |
| 2 | 74.57 ± 6.42 | 79.53 ± 6.41 | 202.66 ± 88.23 | 157.91 ± 7.23 | 505.32 ± 0.87 |

CPU-վայրկյանները process-ի user+system ժամանակի գումարն են։ RSS-ը յուրաքանչյուր job-ի training rank-երի peak-երից առավելագույնն է․ այն ամբողջ VM RAM-ը կամ երկու հանգույցների միաժամանակյա RAM գումարը չէ։ MLflow interval-ը հարթակի գրանցած start/end տարբերությունն է, ոչ invoice-ի allocated hours-ը։ [Azure Monitor time series](reports/azure-monitor.json)-ում պահպանված են per-node CPU և memory samples։ Sampling-ը մեկ րոպե է, հետևաբար կարճ training-ի համար որոշ CPU շարքեր ունեն միայն զրո կամ շատ քիչ արժեքներ․ դրանցից optimization-ի միջին utilization չի եզրակացվում [11]։

## 3.4. Ծախս և գործնական սահմանափակումներ

Azure Retail Prices API-ից 2026-11-13-ին ստացված Linux `Standard_DS2_v2` public rate-ը `northeurope`-ում **0.132 USD/node-hour** է [10]։ Վեց scaling job-երի optimization timer-ով `Σ(nodes×seconds)/3600×rate` proxy-ն 0.01609 USD է, իսկ MLflow գրանցված interval-ներով VM-only proxy-ն՝ 0.06241 USD։ Սրանք invoice չեն և ամբողջ նախագծի արժեքը չեն ներկայացնում։

Provisioning-ը, queue-ի ընթացքում հատկացված ռեսուրսը, idle VM-երը, environment build-ը, pilot-ը, sweep-ը, վերջնական evaluation-ը, storage-ը և container registry-ն այդ proxy-ներում ամբողջությամբ ներառված չեն։ Batch-ի ընթացքում idle timeout-ը 120-ից ժամանակավորապես դարձվել է 900 վրկ՝ կրկնվող cold start-երը նվազեցնելու համար, min=0/max=2 պայմանը պահպանելով։ Փորձերի ավարտից հետո այն վերադարձվել է 120 վրկ։ Վերջնական live ստուգմամբ currentNodeCount=0 և targetNodeCount=0 են՝ [compute snapshot](reports/compute-final-state.json)։

[Cost Management query](reports/azure-cost-query.json)-ը resource group-ի MonthToDate ActualCost հարցման պահին billing rows չի վերադարձրել։ Փաստացի billed total-ը դեռ անհասանելի է և զրո չի հայտարարվում։ Հանձնվող արժեքային գնահատումը սահմանափակվում է ստուգված public rate-ով, հստակ սահմանված VM-only proxy-ներով և այս բացահայտմամբ։ Billing-ի թարմացումից հետո պետք է լրացնել իրական daily service totals-ը։

Տվյալների ընտրանքը վերաբերում է մեկ հարթակի տպագրական աճուրդներին և չունի ամբողջ արվեստի շուկայի ներկայացուցչականություն։ Artist/title alias-ները, generic վերնագրերի overgrouping-ը, missing մետատվյալները և outer-area proxy-ն կարող են ազդել սխալի վրա։ Grouped split-ը ժամանակագրական holdout չէ․ ապագա շուկայական գների վրա նույն ճշտությունը չի հաստատվել։ Վեց random trial-ը ամբողջ որոնման տարածքի optimum չի երաշխավորում։

## 3.5. Ապացույցների վերարտադրում

Հիմնական հիմքերը՝ [scaling summary](reports/scaling-summary.json), [CSV](reports/scaling-runs.csv), [trial-երի ամբողջ ցանկ](reports/sweep-results.json), [final evaluation](reports/final-evaluation.json), [անկախ վերահաշվարկ](reports/result-verification.json) և [job artifact-ներ](reports/evidence/jobs)։ `tools/build_results.py`-ը վերահաշվարկում է համեմատությունն ու գծապատկերները։ `tools/verify_results.py`-ը վերահաշվարկում է վերջնական սխալները։ Մոդելի encoder-ը, manifest-ը և selection-ը հասանելի են `models/best/`-ում։


---

# Եզրակացություններ

Իրականացվել է արվեստի տպագրական գործերի աճուրդային գների մետատվյալային կանխատեսման վերարտադրելի համակարգ՝ տվյալների ստուգմամբ, train-only encoder-ով, versioned Azure assets-ով, PyTorch DDP-ով և MLflow պատմությամբ։ Պատրաստվել է 42,246 lot-ի grouped dataset, և իրական Azure հանգույցներով ավարտվել են երեք զույգ scaling փորձեր։ Երկու-node բաշխումը հաստատված է job configuration-ով և տարբեր hostname-ներով rank-երի artifact-ներով։

Նույն 30-epoch workload-ի optimization time-ը մեկ հանգույցով միջինում 23.48 վրկ է, երկու հանգույցով՝ 61.38 վրկ։ S=0.3826, E=0.1913 արժեքները ցույց են տալիս, որ ընտրված փոքր CPU MLP-ի համար հավելյալ հանգույցը արագացում չի ապահովել։ Այս կոնֆիգուրացիայում մեկ հանգույցը գործնականորեն նախընտրելի է նույն մոդելի ուսուցման համար։ Արդյունքը չի տարածվում ինքնաբերաբար ավելի մեծ մոդելի, GPU-ի կամ այլ ցանցային միջավայրի վրա։

Առանձին վեց-trial random sweep-ը ընտրել է lr=0.003, width=64, weight_decay=0.0001 կարգավորումը՝ միայն validation RMSE-ով։ Frozen checkpoint-ի վերջնական test գնահատումը տվել է MAE=101.077 EUR և RMSE=251.450 EUR՝ 6,236 lot-ում։ Մոդելը պահպանված է GitHub-ում և գրանցված Azure-ում, checkpoint/data hash-երը և metric-ների անկախ վերահաշվարկը ստուգված են։

Անկախ trial-երի զուգահեռացումը թույլ է տվել օգտագործել երկու հանգույցը տարբեր կարգավորումներ որոնելու համար՝ առանց նույն մոդելի gradient synchronization-ի։ Այս աշխատանքի չափումները չեն ներառում sweep-ի serial-versus-parallel վերահսկվող համեմատություն, հետևաբար դրա արագացման քանակական պնդում չի արվում։

Ծախսը ներկայացված է պաշտոնական public VM rate-ով և հստակ սահմանված ժամանակային proxy-ներով։ Billing API-ն դեռ գումար չի վերադարձրել, ուստի ամբողջ նախագծի փաստացի արժեքը մնում է չհաստատված։ Աշխատանքի մյուս սահմանափակումներն են մեկ շուկայական հարթակը, նույն գործերի նույնականացման անորոշությունը, ժամանակագրական test-ի բացակայությունը, ընդամենը երեք կրկնությունն ու վեց որոնման trial-ը։ Հետագա զարգացումները կարող են ներառել tree-based մոդելի համեմատություն, temporal holdout, ավելի մեծ workload-ի DDP profiling և billing-ի վերջնական reconciliation։


---

# Գրականության ցանկ

Սկզբնական աշխատանքի [աղբյուր-փաստաթղթում](docs/source/coursework-brief.md) տրված [1–6] համարակալումը պահպանվում է։ Սկզբնական ցանկը ստուգվել է 2026-11-10-ին, տվյալների և ծախսերի լրացումները՝ 2026-11-13-ին։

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


---

# Հավելված․ գործարկում և հանձնվող ֆայլեր

Սկսել [տեղադրման ուղեցույցից](docs/01-start.md), ապա հետևել [տվյալների](docs/02-data.md), [Azure setup-ի](docs/03-azure.md), [փորձերի](docs/04-experiments.md) և [GitHub-ի](docs/05-github.md) հրահանգներին։ Պաշտպանության հարցերն ու բացատրությունները՝ [ուղեցույցում](docs/06-defense.md)։

Ավարտված փորձերի թվային հիմքը՝ [scaling summary](reports/scaling-summary.json), [CSV](reports/scaling-runs.csv), [sweep trials](reports/sweep-results.json), [վերջնական գնահատում](reports/final-evaluation.json)։ [Ընտրված մոդելը](models/best/selection.json) ունի checkpoint-ի և տվյալների SHA256-ը։ Իրական workbook-ը, պատրաստված dataset-ը և միջանկյալ մեծ ֆայլերը չեն ներառվում Git-ում․ դրանք վերականգնվում են attribution-ով պահպանված download/prepare գործիքներով։

```bash
python -m src.predict --model-dir models/best --input examples/artworks.csv --output predictions.csv
```

`examples/artworks.csv`-ը պատկերավոր արհեստական input է․ ստացվող գինը շուկայական գնահատման երաշխիք չէ։

```bash
python -m tools.build_results
python -m tools.build_manuscript
```

Առաջին հրամանը պահանջում է տեղային ներբեռնված վեց scaling artifact-ները։ Երկրորդը միավորում է հանձնվող Markdown գլուխները։ Azure Studio-ում job ID-ներով հասանելի են լրիվ logs-ը և MLflow պատմությունը։
