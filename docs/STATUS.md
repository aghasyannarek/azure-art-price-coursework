# Նախագծի վիճակը

Ստուգման ամսաթիվ՝ 2026-11-13։

Իրական տվյալներով Azure փորձերն ավարտված են։ Ամբողջական աշխատանքը՝ [COURSEWORK.md](../COURSEWORK.md)։

- Տվյալները՝ 42,246 print-auction lot / 23,525 խումբ, 410 հատկանիշ, EUR։ Train/validation/test՝ 29,755 / 6,255 / 6,236։ Աղբյուրի hash-երը և train-only feature fitting-ը ստուգված են։
- Azure՝ `ml-art-coursework`, `northeurope`, `art-cpu`, `Standard_DS2_v2`, min=0/max=2, environment `art-price-cpu:1`, data `art-prices:2`։
- `westeurope`-ում բավարար quota-ն workspace ստեղծելու թույլտվություն չապահովեց։ Region access rejection-ից հետո նույն նախագիծը հաջող ստեղծվեց `northeurope`-ում։ Resource group-ի metadata location-ը մնում է `westeurope`։
- Երկու-epoch validation-only Azure pilot-ը ավարտված է։ Scaling փորձերն ավարտվել են frozen commit `588174c35f3c899c99e7234028f86dc3b7c65e96`-ով՝ seeds=42,43,44, մեկ և երկու իրական հանգույցով։
- DDP artifact-ներում հաստատված են world_size=2, rank=0/1 և երկու տարբեր hostname-ներ։
- Տեղային single/two-process runtime test-ը և տվյալների, batching-ի, configuration-ի ու quota parser-ի թեստերն անցել են։ Mocked quota թեստերը տարանջատված են պահպանված live cloud պատասխաններից։
- Private GitHub՝ [azure-art-price-coursework](https://github.com/aghasyannarek/azure-art-price-coursework)։ Source-ը և արդյունքները հրապարակվում են նույն պահոցում։
- Ծախսի պաշտոնական public VM rate-ը պահպանված է։ Cost Management-ը ստուգման պահին դեռ billing rows չի վերադարձրել․ սա զրոյական ծախսի ապացույց չէ։

Վեց scaling job-երը և վեց-trial sweep-ը ավարտված են։ Frozen search winner-ի test MAE-ն 101.077 EUR է, RMSE-ն՝ 251.450 EUR, N=6,236։ NumPy վերահաշվարկը, checkpoint/data/encoder hash-երը և ընտրության ժամանակը ստուգված են։ Մոդելը գրանցված է որպես `art-price-regressor:1` և ներառված է պահոցում։

Մեկ-node optimization time-ի միջինը 23.485 վրկ է, երկու-node DDP-ինը՝ 61.377 վրկ․ S=0.3826, E=0.1913։ Բոլոր 31 տեղային թեստերն անցել են, GitHub Actions-ի software checks-ը ևս հաջող է։

Idle timeout-ը վերադարձված է 120 վրկ, min=0/max=2։ Վերջնական live ստուգմամբ cluster-ը նվազել է 0 հանգույցի՝ [ապացույց](../reports/compute-final-state.json)։ Billing API-ն դեռ rows չի վերադարձրել, հետևաբար ամբողջ նախագծի billed total-ը չի հաստատվել․ պահպանված public rate-ով proxy-ները դրանից տարանջատված են։
