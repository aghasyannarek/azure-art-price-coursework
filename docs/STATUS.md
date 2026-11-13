# Նախագծի վիճակը

Ստուգման ամսաթիվ՝ 2026-11-13։

## Պատրաստված է

- Սկզբնական DOCX-ի տեքստը փոխարկված է Markdown-ի՝ պահպանված վեց արտաքին հղումներով։
- Ստեղծված են տվյալների download/normalization/preparation գործիքները և versioned manifest-ը։
- Իրականացված են CPU PyTorch regressor, DDP training, checkpoint և inference կոդերը։
- Պատրաստված են Azure cluster/environment/data և baseline/DDP/sweep YAML-երը։
- Ավելացված են տեղային setup, GitHub Actions և Markdown ուղեցույցներ։
- Գրված են ներածության, տեսական ու նախագծային գլուխների սկզբնական տարբերակները և փորձերի արձանագրությունը։
- Իրական workbook-ը ներբեռնված է, MD5-ը համընկնում է repository-ի հետ։ Տվյալների review-ը և վերարտադրելի profile/check գործիքները պատրաստ են։
- Dataset v2-ը ներառում է 42,246 lot / 23,525 խումբ․ train=29,755, validation=6,255, test=6,236։ Azure asset-ի հղումը `azureml:art-prices:2` է։

## Տեղային ստուգումներ

- 27 unit test անցել է՝ grouped split, unseen categories, global batch equivalence, manifest, invalid price, comparison guard-եր, Azure configuration, workbook parser և provider/quota error handling։ Provider/quota ստուգումների 12 թեստը mocked պատասխաններով են։ Live quota-ի հիմքը առանձին պահպանված Azure response-ն է։
- Python 3.11/PyTorch կախվածությունները տեղադրված են։ `pip check`-ը հակասություններ չի գտել։
- Սինթետիկ տվյալներով մեկ-process ուսուցումը, checkpoint-ի վերբեռնումը, test օրինակների քանակը և prediction-ը ստուգված են։ Սրանք ծրագրային ստուգումներ են, ոչ իրական dataset-ի արդյունքներ։
- Իրական v2 տվյալներով երկու-epoch տեղային ուսուցումը հաջող է։ Միայն validation-ն է գնահատվել․ վերջնական test-ը չի գնահատվել։
- Prepared checksum-երը, train-only encoder-ի կրկնակի fit-ը, finite tensor-ները և shared artwork/image ID-ների split disjointness-ը ստուգված են։
- Օգտատիրոջ terminal-ից Azure login-ը հաջող է, subscription-ը Enabled է, ML provider-ը Registered է։ Պահպանված 127-entry live պատասխանը հաստատում է `westeurope`-ում 20 regional և 6 DSv2-family ազատ dedicated vCPU՝ պահանջվող 4/4-ի դիմաց։ Matcher-ի DSv2/NDSv2 substring սխալը ուղղված է և regression test ունի։ Ապացույց՝ `reports/azure-quota-assessment.json` և դրա immutable source capture-ը։
- Պատրաստված են `azure/workspace.yaml` և `tools/setup_azure.sh`՝ workspace/cluster/environment/data գրանցման համար։ Workspace YAML-ը բեռնվել է Azure SDK-ով, shell syntax-ը ստուգված է։ Cloud provisioning-ը դեռ չի կատարվել։
- Օգտատիրոջ terminal-ի setup-ը հաղորդվել է `OK` արդյունքով։ Այս session-ում full DDP test-ի կրկնությունը ընդհատվել է, քանի որ sandbox-ը արգելում է socket կապերը։ Այստեղ երկու-process արդյունքը անկախ չի հաստատվել։
- Python ֆայլերի syntax compilation-ը, YAML parse-ը, baseline/DDP invariants-ը և shell syntax-ը ստուգված են։
- Տեղադրված Azure ML SDK-ով baseline/DDP job-երի տեղային validation-ը հաջող է։ Sweep, compute և environment ֆայլերը հաջող բեռնվել են SDK schema loader-ով։ Սա cloud հասանելիության ստուգում չէ։

## Դեռ անհրաժեշտ է

- Ստուգել իրական կրեդիտի մնացորդը, սակագինը և VM-ի փաստացի հասանելիությունը։ Quota-ն հաստատված է `westeurope`-ի capture-ի պահին։
- Ստեղծել cloud ռեսուրսները, կատարել առնվազն երեք զույգ scaling փորձ և առանձին sweep։
- Լրացնել իրական արդյունքները, cost հաշվետվությունը և եզրակացությունները։
- Հաստատել GitHub login-ը, ստեղծել remote պահոցը և push անել։

## Session-ի սահմանափակումները

`az account show`-ը տեղային cache-ից ցույց է տվել enabled subscription, իսկ `ml` extension-ը տեղադրված է։ Live Azure հարցումը ձախողվել է DNS/network սահմանափակման պատճառով։ `gh auth status`-ը նույնպես ձախողվել է․ սովորական terminal-ից պետք է ստուգել մուտքը։ 2026-11-13-ին dataset-ի download-ը այս session-ից նույնպես ձախողվել է DNS/network սահմանափակմամբ։ Azure ռեսուրսներ և remote GitHub պահոց այս session-ից չեն ստեղծվել։ Ոչ մի գումար չի ծախսվել այս session-ի cloud հրամաններով։
