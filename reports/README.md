# Հաշվետվություններ և ապացույցներ

Սկսել [իրական փորձերի ամփոփումից](experiment-results.md)։ Ամբողջական աշխատանքը՝ [COURSEWORK.md](../COURSEWORK.md)։

- [Տվյալների review](data-review.md), profile, normalization և v2 manifest՝ իրական dataset-ի ստուգումներ։
- [Scaling համեմատություն](comparison.md), [թվային ամփոփում](scaling-summary.json), [CSV](scaling-runs.csv) և `figures/`՝ երեք զույգ Azure job-երի արդյունքներ։
- [Sweep](sweep-results.json)՝ բոլոր վեց trial-երը և validation-ով ամրագրված ընտրությունը։
- [Վերջնական գնահատում](final-evaluation.json), [Azure/MLflow metadata](final-evaluation-job.json) և [անկախ վերահաշվարկ](result-verification.json)։
- [Job evidence-ի բացատրություն](evidence/README.md), [image digest](environment-image.json), [Azure Monitor samples](azure-monitor.json)։
- [Public VM rate](azure-retail-price.json), [փաստացի billing query](azure-cost-query.json), [compute lifecycle](compute-lifecycle.json)։ Billing rows-ը դեռ բացակայում են․ invoice total-ը հաստատված չէ։

Գծապատկերների error bar-երը երեք կրկնությունների sample SD-ն են։ Timer-based cost proxy-ները չեն ներառում ամբողջ նախագծի allocated/idle և օժանդակ ծառայությունների արժեքը։ Միջանկյալ մեծ artifact-ները `downloads/` ignored պանակում և Azure-ում են։
