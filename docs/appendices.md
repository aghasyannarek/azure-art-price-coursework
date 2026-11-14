# Հավելվածներ

## Հավելված Ա Տեղադրում և գործարկում

Նոր համակարգչում նախագիծը տեղադրելու համար կիրառվում են հետևյալ հրամանները։ Պահոցը մասնավոր է և պահանջում է հասանելիություն ունեցող GitHub հաշիվ։

```bash
git clone https://github.com/aghasyannarek/azure-art-price-coursework.git
cd azure-art-price-coursework
bash tools/setup_local.sh
source .venv/bin/activate
```

Տվյալները նոր տեղային պատճենում պատրաստելու հրամաններն են

```bash
python tools/download_data.py
python tools/normalize_repod.py
python tools/prepare.py --input data/raw/artworks-v2.csv --output data/prepared/artworks-v2 --currency EUR --seed 42 --kind real
python -m tools.check_prepared
```

Azure-ի փորձերն իրական ռեսուրսներ են օգտագործում։ Նոր փորձերի համար պետք է ընտրել նոր պլանի ֆայլ, որպեսզի պահպանված շարքի գրառումները չխառնվեն նոր արդյունքներին։

```bash
az login
bash tools/setup_azure.sh --region northeurope
python tools/submit.py smoke --wait
python -m tools.run_experiments --sweep --plan reports/my-experiment-plan.json
```

[Azure-ի մանրամասն քայլեր](03-azure.md), [փորձերի գործարկման ուղեցույց](04-experiments.md)

## Հավելված Բ Նոր գնի կանխատեսման օրինակ

Մուտքային CSV ֆայլն ունի հետևյալ դաշտերը։

```csv
artwork_id,year,area,artist,technique,signature,condition
illustrative-example,1980,2000,Unknown artist,lithograph,,
```

Պահպանված մոդելով կանխատեսման հրամանն է

```bash
python -m src.predict --model-dir models/best --input examples/artworks.csv --output /tmp/artwork-predictions.csv
```

Այս օրինակի համար մոդելի լոգարիթմական ելքը մոտ 4.4865003 է, իսկ գնի կանխատեսումը՝ 87.81 EUR։ Օրինակը կազմված է հաշվարկը ցույց տալու համար և չունի հայտնի իրական վաճառքի գին։ Մակերեսը ներկայացվում է սմ²-ով։

## Հավելված Գ Նախագծի ֆայլերը և արդյունքների ստուգումը

| Ֆայլ կամ պանակ | Նշանակություն |
|---|---|
| `src/` | Տվյալների պատրաստում, ուսուցում և կանխատեսում |
| `azure/` | Հաշվարկային միջավայրի և գործարկումների կարգավորումներ |
| `models/best/` | Ընտրված մոդելն ու հատկանիշների կանոնները |
| `reports/` | Իրական չափումները, գծապատկերներն ու ստուգումները |
| `docs/` | Գլուխները և ներկայացման պատրաստման նյութերը |

Հիմնական փորձերը գործարկվել են կոդի `588174c35f3c899c99e7234028f86dc3b7c65e96` տարբերակով։ Մոդելի և տվյալների SHA256 արժեքներն ու Azure-ի գործարկումների անունները պահպանված են արդյունքների ֆայլերում։ Նախագծի 31 ծրագրային ստուգումներն անցել են։ [Գործարկումների ֆայլեր](../reports/evidence/jobs/), [մոդելի ընտրություն](../models/best/selection.json), [տվյալների տարբերակ](../reports/dataset-manifest-v2.json)

Պահպանված արդյունքների վերահաշվարկի և փաստաթղթի հավաքման հրամաններն են

```bash
python -m tools.build_results
python -m tools.verify_results
python -m tools.build_manuscript
```

[Մանրամասն արդյունքներ](../reports/experiment-results.md), [մոդելի մաթեմատիկան](08-model-math.md), [ներկայացման խոսք](07-presentation-script.md)

Ծրագրի և գրավոր նյութերի պատրաստման ընթացքում օգտագործվել է AI-ի աջակցությունը։ Կատարված աշխատանքը ստուգվում է պահպանված կոդով, իրական տվյալներով և Azure-ի գործարկումների արդյունքներով։
