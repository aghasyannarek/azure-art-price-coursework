# Azure setup-ի փաստացի վիճակը

North Europe workspace-ը և cluster-ը հաջող են ստեղծված։ Agent-ի live ստուգմամբ հաստատվել են `ml-art-coursework` (`northeurope`), `art-cpu` (`Standard_DS2_v2`, min=0, max=2), environment `art-price-cpu:1` և data asset `art-prices:2`։ Երկու-epoch Azure pilot-ը ավարտվել է `Completed` վիճակով, իսկ checkpoint-ը ներբեռնված և բեռնված է PyTorch-ով։

Ստորև պահպանված է նախորդ region-access խնդրի պատմությունը։

Աղբյուր՝ օգտատիրոջ terminal-ից տրամադրված Azure CLI output, 2026-11-13։

- `westeurope`-ի quota check-ը հաջող է՝ 20 regional / 6 DSv2-family ազատ dedicated vCPU։
- `rg-art-coursework` resource group-ը ստեղծված է `westeurope` metadata location-ով։
- Workspace-ի ARM template validation-ը ձախողվել է `InvalidTemplateDeployment` / `RequestDisallowedByAzure` սխալով։ Պատճառը `locationineligible` է՝ region-ը նոր հաճախորդի ռեսուրսներ չի ընդունում։
- Սխալը վերաբերում է workspace-ին և դրա storage, Key Vault, Log Analytics և Application Insights ռեսուրսներին։
- Script-ը դադարել է workspace-ի փուլում․ cluster/environment/data create քայլերը չեն հասել կատարման, training job չի submit արվել։

Սա quota-ի պակաս չէ։ Microsoft-ի [region-access ուղեցույցը](https://learn.microsoft.com/en-us/azure/azure-resource-manager/troubleshooting/error-region-access-policy) խորհուրդ է տալիս ընտրել այլ region, եթե այս region-ի հատուկ պահանջ չկա։

Ընտրված այլընտրանքը `northeurope`-ն է․ դրա quota-ն և workspace/cluster deployment-ը այժմ հաստատված են։ Թարմացված setup script-ը region-ը փոխանցում է quota check-ին ու workspace creation-ին, իսկ cluster-ը ժառանգում է workspace-ի region-ը։

Գոյություն ունեցող resource group-ը վերօգտագործվում է՝ metadata location-ը չփոխելով։ Azure-ում resource group-ի և դրա ռեսուրսների region-ները կարող են տարբեր լինել․ [Microsoft ուղեցույց](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/manage-resource-groups-portal)։ Failed deployment-ի մնացորդները կամ այլ ռեսուրսները ավտոմատ չեն ջնջվում։
