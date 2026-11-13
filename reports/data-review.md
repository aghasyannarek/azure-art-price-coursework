# Տվյալների որակի և պատրաստման հաշվետվություն

Ստուգվել է՝ 2026-11-13։ Արդյունք՝ 42,246 distinct print-auction lot պատրաստ է վերահսկվող ուսուցման/բաշխման փորձերին։ Dataset-ը արվեստի ամբողջ շուկայի ներկայացուցչական ընտրանք չէ։

## Աղբյուր, միավոր և ընդգրկում

Mauer, P. (2024), [Art auction result of prints](https://doi.org/10.18150/AEQF8C), RepOD V1, Open Data Commons Open Database License 1.0։ Սկզբնական `results_2024_05_11.xlsx` ֆայլի repository MD5-ը `0bb522ed30c0e099f1d778abb0df2405` է․ ներբեռնված ֆայլի MD5-ը համընկնում է։ Օգտագործվել է միայն `Sheet1`-ը՝ 60,060 ոչ դատարկ տողով և 22 սյունակով։ Workbook-ի մյուս sheets-ը չեն խառնվել dataset-ին։

Գրառման grain-ը աճուրդային lot-ի snapshot-ն է, ոչ պարտադիր եզակի ֆիզիկական արվեստի գործը։ Նույն lot-ը կարող է կրկնվել, իսկ նույն հեղինակի նույն վերնագրով prints-ը կարող են տարբեր editions լինել։

Արժույթի հիմքը dataset-ին ուղեկցող [Mauer և Paszkiel (2024) հոդվածն](https://doi.org/10.3390/app142311006) է, որտեղ գները նկարագրվում են EUR միավորով։ Workbook-ը առանձին per-row currency սյունակ չունի, ուստի յուրաքանչյուր lot-ի արժույթը անկախ չի վերաստուգվել։ Raw estimation դաշտում 2,052 տող պարունակում է € նշան․ այն օգտագործվել է միայն որպես լրացուցիչ համահունչ ապացույց, ոչ մոդելի հատկանիշ։

Ֆայլի փաստացի auction dates-ը ընդգրկում է 2020-11-04–2024-05-11 ժամանակահատվածը։ Metadata-ի 2024 ժամանակային նկարագրությունը ամբողջ workbook-ի պատմական ընդգրկումը չի ներկայացնում։ Ուստի dataset-ը չի պիտակավորվում որպես միայն 2024 վաճառքների ընտրանք։

## Բացառումների հաշվեկշիռ

Ստորև կատեգորիաները փոխադարձաբար բացառող են՝ adapter-ի ֆիքսված ստուգման հերթականությամբ։

| Պատճառ | Տողեր | Սկզբնական 60,060-ի բաժին |
|---|---:|---:|
| Բացակայող artist/title նույնականություն | 10,315 | 17.174% |
| Print scope-ից դուրս կամ չհաստատված technique/object | 6,136 | 10.216% |
| Բացակայող կամ ոչ դրական գին | 3 | 0.005% |
| Նույն lot-ի հակասող գների snapshots | 674 | 1.122% |
| Կրկնվող նույն lot-ի ավելորդ snapshots | 686 | 1.142% |
| Պահպանված distinct lot-եր | 42,246 | 70.340% |

Բոլոր պատճառներով հեռացված տողերի գումարը և պահպանված տողերը տալիս են սկզբնական 60,060-ը։ Raw տվյալներում հայտնաբերվել է 378 canonical lot՝ մեկից ավելի գներով։ Print scope-ի և identity ստուգումներն անցած մասում դրանցից 334 lot / 674 snapshot է բացառվել։ Սա կանխում է նույն lot-ի համար կամայական target ընտրելը։ Մնացած կրկնվող lot-երի դեպքում ընտրվել է առավել ամբողջական մետատվյալներով snapshot-ը, հավասարության դեպքում՝ ավելի վաղ source row-ը։

## Feature մաքրում և բացակայող արժեքներ

Գները սկզբնական ֆայլում թվային են։ Price-ի վերին cutoff չի կիրառվել․ պահպանված lot-երի գները 1–35,000 EUR միջակայքում են։ Բարձր գինը միայն իր մեծության պատճառով սխալ չի համարվել։ Մեդիանը 89 EUR է, 99-րդ percentile-ը՝ 1,710 EUR։ RMSE-ն կարող է զգայուն լինել բարձր գներով փոքր հատվածի նկատմամբ։

Չափերը տեքստ են, օրինակ՝ `70×50×0.1 cm`։ Area feature-ը երկու ամենամեծ axes-ի արտադրյալի proxy է՝ cm²-ով։ `cm/mm/m`-ը փոխարկվում են նույն միավորին։ Չափերը կարող են վերաբերել նաև շրջանակին։ Անհասկանալի ձևաչափը կամ հոդվածի Appendix A-ում նշված 10–10,000 cm² միջակայքից դուրս արժեքը դառնում է missing․ lot-ը չի հեռացվում։ Սա հեռացրել է նաև ֆայլում եղած ակնհայտ անհնար area արժեքների ազդեցությունը scaling-ի վրա։

YEAR-ը ընդունվում է միայն որպես ամբողջ թիվ՝ 1000-ից մինչև տվյալ lot-ի վաճառքի տարին։ Range-երը, circa տեքստը և ապագա արժեքները չեն գուշակվում․ դրանք դառնում են missing։ Signature-ի spreadsheet error նշանները նույնպես դառնում են missing։

| Feature | Պահպանված մասում missing | 42,246-ի բաժին |
|---|---:|---:|
| year | 17,143 | 40.579% |
| area | 5,916 | 14.004% |
| signature | 283 | 0.670% |
| condition | 2,755 | 6.521% |

Train median-ները, mean/standard deviation-ը և categorical vocabulary-ն fitted են միայն train rows-ով։ YEAR/area-ի missing indicator-ները պահպանվում են։ Գինը, estimation-ը, description-ը, expert-ը, auction date-ը, URL-ը և image ID-ն model input չեն․ lot/image identifiers-ը ծառայում են միայն deduplication/grouping-ին։

## Խմբավորում և split ստուգումներ

Artist անունների diacritic/case/punctuation տարբերությունները և պարզ birth/death suffix-ները նորմալացվում են։ Նույն artist/title, canonical lot ID կամ image ID կապերը միավորվում են transitive խմբերի մեջ։ Կա 23,525 խումբ, ամենամեծում՝ 239 lot։ Generic վերնագրերը կարող են տարբեր editions-ը միավորել․ դա նվազեցնում է անկախ խմբերի արդյունավետ թիվը։ Չճանաչված անունների կամ վերնագրերի alias-ները դեռ կարող են բաց թողնվել, ուստի կատարյալ physical-artwork նույնականացում չի պնդվում։

| Split | Տողեր | Խմբեր |
|---|---:|---:|
| Train | 29,755 | 16,467 |
| Validation | 6,255 | 3,529 |
| Test | 6,236 | 3,529 |

Բաժանման seed=42։ Group ID-ները և shared image ID-ները չեն հատվում split-երի միջև։ Հաստատվել է lot ID-ների եզակիությունը, բոլոր prepared checksum-երի համապատասխանությունը, finite tensor-ները և feature encoder-ի նույնությունը միայն train-ով անկախ կրկնակի fit-ի հետ։ Մուտքային feature-ների վերջնական թիվը 410 է։

## Մնացած ռիսկեր և օգտագործման սահմաններ

| Խնդիր | Կարևորություն | Գործնական հետևանք |
|---|---|---|
| YEAR-ի մոտ 41% missing | Միջին | Տարեթվի ազդեցության գնահատումը սահմանափակ է․ կիրառվել են train-only imputation և missing flag։ |
| Generic վերնագրեր և չճանաչված alias-ներ | Միջին | Խմբավորումը proxy է, ոչ կատարյալ ֆիզիկական նույնականացում։ |
| Չկա առանձին row-level currency կամ price-basis սյունակ | Միջին | Հետևում ենք dataset-ի նկարագրած EUR final-price միավորին․ fees/hammer տարբերությունը անկախ չի հաստատվել։ |
| Ծանր գնային պոչ | Միջին | MAE-ն և RMSE-ն պետք է ներկայացնել միասին, ոչ թաքցնել բարձր սխալներով lot-երը։ |
| Ֆիքսված grouped random split | Սահմանված scope | Սա unseen artwork-group գնահատում է նույն շուկայական ընտրանքի ներսում, ոչ ապագա տարիների temporal forecast։ |

## Վերարտադրում և տարբերակներ

```bash
python -m tools.inspect_repod
python tools/normalize_repod.py
python tools/prepare.py --input data/raw/artworks-v2.csv --output data/prepared/artworks-v2 --currency EUR --seed 42 --kind real
python -m tools.check_prepared
```

Գեներացիայի հրամանները չեն վերագրում արդեն պատրաստված CSV/dataset պանակը։ Դրանք կրկնելու համար օգտագործել նոր output version, ոչ ջնջել ամրագրված dataset-ը։ Տեղային նախնական v1-ը մերժվել է չափերի validation-ի ավարտից առաջ և cloud փորձերում չի օգտագործվում։ Ընտրված տարբերակը v2 է՝ `data/prepared/artworks-v2`, Azure reference՝ `azureml:art-prices:2`։

Ապացույցներ՝ [raw profile](data-profile.json), [normalization v2](normalization-v2.json), [v2 manifest](dataset-manifest-v2.json), [preparation checks](preparation-checks.json)։ Exact checks-ը պահպանված են `tools/inspect_repod.py` և `tools/check_prepared.py`-ում։

Իրական v2 տվյալներով երկու-epoch տեղային validation-only training check-ը հաջող է։ Այն չի համարվում Azure փորձ, scaling ապացույց կամ վերջնական test գնահատում։ Տվյալների պատրաստման այս փուլում test metric չի հաշվարկվել։
