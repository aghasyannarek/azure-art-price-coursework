# Փաստացի փորձերի արդյունքներ

Այս պանակում կան dataset-ի փաստացի review-ը, aggregate profile-ը, normalization քանակները, v2 manifest-ը և պատրաստման ստուգումները։ Իրական Azure training/scaling արդյունքներ դեռ չկան։

Սկսել [տվյալների review-ից](data-review.md)։ `local-pilot.json`-ը երկու-epoch տեղային validation-only ծրագրային ստուգում է, ոչ Azure համեմատության կամ վերջնական test-ի արդյունք։

[Azure quota assessment](azure-quota-assessment.json)-ը փաստացի պահպանված Azure response-ի ուղղված դասակարգումն է․ բավարար է երկու DS2_v2 հանգույցի համար։ Source capture-ը `evidence/`-ում է։ Սա quota-ի ապացույց է, ոչ VM provisioning-ի կամ training-ի արդյունք։

[Azure setup status](azure-setup-status.md)-ը փաստաթղթավորում է `westeurope`-ի region-access մերժումը և հաջորդ region candidate-ը։ Բավարար quota-ն deployment eligibility չի երաշխավորում։

Փորձերից հետո այստեղ պահվում են dataset review-ը, տվյալների manifest-ի պատճենը, job ID-ների ցանկը, չափումների ամփոփումը, համապատասխան ապացույցները և ծախսի հաշվարկը։ `tools/compare.py`-ը փաստացի scaling artifact-ներից ստեղծում է `comparison.md`-ը։

Սինթետիկ smoke test-ի տվյալները և unit test fixture-ները չեն օգտագործվում որպես կուրսայինի փորձարարական արդյունք։ Մեծ մոդելներն ու ամբողջական dataset-ները պահել առանձին, իսկ այստեղ նշել version/hash-ը և ստուգելի աղբյուրը։
