# Նեյրոնային ցանցը, կանխատեսումը և ալգորիթմները

Նարեկ Աղասյանի կուրսային աշխատանքի պաշտպանության պատրաստում։ Հավասարումները համապատասխանում են նախագծի իրական կոդին և պահպանված մոդելին։ Հիմնական խոսքից հետո ներկայացման 9–12-րդ սլայդները կարելի է բացել հարցուպատասխանի ժամանակ։

## 1. Մոտ մեկ րոպեում ներկայացվող պատասխանը

«Օգտագործել եմ վերահսկվող ուսուցմամբ ռեգրեսիոն բազմաշերտ պերսեպտրոն՝ MLP։ Մուտքը գործի մետատվյալների 410 թվային հատկանիշներն են։ Ցանցն ունի երկու Linear/ReLU թաքնված շերտ և մեկ գծային ելք։ Scaling փորձերում թաքնված լայնությունը 128 է, իսկ վեց-trial որոնումից ընտրված մոդելում՝ 64։

Ցանցը կանխատեսում է log(1 + price) մեծությունը։ Կորուստը այդ տարածքում mean squared error-ն է։ PyTorch autograd-ը backpropagation-ով հաշվում է gradient-ները, իսկ AdamW-ն թարմացնում է կշիռներն ու bias-ները։ Գին ստանալու համար կիրառում եմ exp(z) − 1 հակադարձ փոխակերպումը և արդյունքը սահմանափակում ներքևից զրոյով։

Երկու հանգույցով ուսուցման դեպքում DDP-ն միջինացնում է տեղային gradient-ները։ Պարամետրերի որոնման համար օգտագործել եմ սահմանափակ random search։ Checkpoint-ի և trial-ի ընտրության չափանիշը validation RMSE-ն է, իսկ վերջնական MAE/RMSE-ն հաշվվում է եվրոյով»։

## 2. Ի՞նչ ալգորիթմներ և մեթոդներ են օգտագործվել

| Մեթոդ | Դերը աշխատանքում |
|---|---|
| Fully connected MLP | Մետատվյալներից գնի ռեգրեսիոն մոդել |
| ReLU | Թաքնված շերտերի ոչ գծային ակտիվացում |
| Log-target MSE | Ուսուցման կորուստ |
| Backpropagation և autograd | Կորուստի gradient-ների հաշվարկ |
| AdamW | Կշիռների և bias-ների օպտիմալացում |
| DDP և Gloo | Երկու CPU հանգույցների gradient synchronization |
| Random search | Learning rate-ի, width-ի և weight decay-ի ընտրություն |
| Median imputation, standardisation, one-hot encoding | Մուտքային հատկանիշների պատրաստում |
| Grouped split | Կապակցված օրինակները նույն dataset մասում պահող բաժանում |

PyTorch-ը իրականացնում է ցանցն ու ավտոմատ տարբերակումը։ Azure Machine Learning-ը տրամադրում է հաշվարկային միջավայրն ու job-երի կառավարումը։ MLflow-ը պահպանում է փորձերի պատմությունն ու ֆայլերը։ [Ուսուցման կոդ](../src/train.py)

## 3. Ինչպե՞ս են վեց դաշտերից ստացվում 410 թվեր

Մուտքային դաշտերն են `year`, `area`, `artist`, `technique`, `signature`, `condition`։

| Բաղադրիչ | Թվային մուտքերի քանակ |
|---|---:|
| Standardised year և area | 2 |
| Year-ի և area-ի missing flags | 2 |
| Artist, 128 պահպանված կատեգորիա և unknown bucket | 129 |
| Technique, 128 պահպանված կատեգորիա և unknown bucket | 129 |
| Signature, 128 պահպանված կատեգորիա և unknown bucket | 129 |
| Condition, 18 պահպանված կատեգորիա և unknown bucket | 19 |
| Ընդամենը | 410 |

Յուրաքանչյուր categorical խմբում մոդելը ստանում է մեկ ակտիվ ցուցիչ։ Վաղուց fitted vocabulary-ում չեղած արժեքը գնում է այդ խմբի unknown bucket։ Կոդը յուրաքանչյուր categorical դաշտի համար պահում է առավել հաճախ հանդիպող առավելագույնը 128 կատեգորիա։

Թվային հատկանիշի փոխակերպումն է

$$
x_j = \frac{v_j-\mu_j}{s_j}.
$$

Այստեղ $v_j$-ն սկզբնական արժեքն է, $\mu_j$-ն՝ train mean-ը, $s_j$-ն՝ train standard deviation-ը։ Բացակայող թվային արժեքը նախ լրացվում է train median-ով, իսկ առանձին missing flag-ը դառնում է 1։ Մոդելում `area`-ն չափերից ստացված outer-area proxy է՝ cm²-ով։

Այս encoder-ը հաշվարկվել է միայն train տվյալներից և պահպանվել է `features.json`-ում։ [Հատկանիշների կոդ](../src/data.py), [պահպանված encoder](../models/best/features.json)

## 4. Ինչպե՞ս է աշխատում մեկ նեյրոնը

Նեյրոնը հաշվում է մուտքերի կշռված գումարը և ավելացնում bias-ը։

$$
a_j=\sum_k w_{jk}x_k+b_j.
$$

$w_{jk}$-ը սովորած կշիռն է, $b_j$-ը՝ սովորած bias-ը։ Կշիռները և bias-ները թարմացվում են ուսուցման ընթացքում։ Bias-ը թույլ է տալիս փոխել նեյրոնի ելքը նաև զրոյական մուտքի դեպքում։

Թաքնված շերտում դրան հաջորդում է ReLU-ն։

$$
\operatorname{ReLU}(a)=\max(0,a).
$$

Օրինակ՝ ReLU(−2) = 0 և ReLU(3) = 3։ Այս ոչ գծային գործողությունը ցանցին թույլ է տալիս սովորել տարբեր պայմաններում տարբեր հարաբերություններ։ Գծային շերտերի միայն հաջորդական կիրառումը, առանց ակտիվացման, համարժեք կլիներ մեկ affine փոխակերպման։ [Linear](https://docs.pytorch.org/docs/2.9/generated/torch.nn.Linear.html), [ReLU](https://docs.pytorch.org/docs/2.9/generated/torch.nn.ReLU.html)

## 5. Ցանցի ամբողջ հավասարումը

Մեկ օրինակի մուտքը գրենք որպես $x\in\mathbb R^{410}$ սյունակվեկտոր։

$$
h_1=\operatorname{ReLU}(W_1x+b_1),
$$

$$
h_2=\operatorname{ReLU}(W_2h_1+b_2),
$$

$$
z=W_3h_2+b_3,
$$

$$
\hat y=\max(0,\exp(z)-1).
$$

$h_1$-ն և $h_2$-ը թաքնված ներկայացումներն են։ $z$-ը log-price տարածքի կանխատեսումն է, իսկ $\hat y$-ը՝ վերջնական գինը EUR-ով։ Վերջին Linear շերտն ունի մեկ ելք։

| Կարգավորում | Scaling մոդել | Ընտրված search մոդել |
|---|---|---|
| Շերտերի լայնություններ | 410, 128, 128, 1 | 410, 64, 64, 1 |
| Սովորող պարամետրեր | 69,249 | 30,529 |
| Learning rate | 0.001 | 0.003 |
| Weight decay | 0.0001 | 0.0001 |
| Ուսուցման epoch-ներ | 30 | 30 |

Ընտրված մոդելի $W_1$-ի չափը $64\times410$ է, $W_2$-ինը՝ $64\times64$, $W_3$-ինը՝ $1\times64$։ PyTorch-ը batch-ի օրինակները պահում է տողերով և Linear գործողության մեջ համապատասխանաբար կիրառում է transpose-ը։

Պարամետրերի հաշվարկը ներառում է յուրաքանչյուր շերտի weights-ը և biases-ը։

$$
(410\cdot64+64)+(64\cdot64+64)+(64\cdot1+1)=30{,}529.
$$

[Ցանցի սահմանումը](../src/train.py), [ընտրված մոդելի կարգավորումները](../models/best/selection.json)

## 6. Ի՞նչ է loss-ը և ինչո՞ւ log(price)

Իրական գինը $y_i$ է, իսկ ուսուցման target-ը

$$
t_i=\log(1+y_i).
$$

$B$ օրինակով batch-ի համար կորուստը

$$
L=\frac1B\sum_{i=1}^{B}(z_i-t_i)^2.
$$

Կոդը դա հաշվում է `nn.MSELoss()`-ով։ $z_i$-ն ցանցի անմիջական ելքն է։ Ուսուցման loss-ի միավորը log-price-ի քառակուսին է։ Գնահատման MAE/RMSE-ն հաշվվում է հակադարձ փոխակերպումից հետո՝ EUR-ով։

Մեկ հաշվարկային օրինակով, եթե իրական գինը 100 EUR է, իսկ inverse-transformed կանխատեսումը՝ 90 EUR, ապա $t=\log(101)$ և $z=\log(91)$։ Այդ օրինակի log-MSE-ն մոտ 0.01087 է։

Dataset-ում գները մեծ տատանում ունեն։ Log փոխակերպումը մեղմացնում է ամենաբարձր գների ազդեցությունը ուսուցման քառակուսային կորստի վրա։ Այդ ընտրությունը ազդում է ուսուցման առաջնահերթությունների վրա։ Բարձր գների սխալները վերջնական EUR-RMSE-ի վրա դեռ մեծ ազդեցություն ունեն։ [MSELoss](https://docs.pytorch.org/docs/2.9/generated/torch.nn.MSELoss.html)

## 7. Ինչպե՞ս է ցանցը սովորում

Մեկ optimization քայլի ընթացքում կատարվում են հետևյալ գործողությունները։

1. Forward pass-ը batch-ի համար հաշվում է $z_i$ կանխատեսումները։
2. Loss function-ը հաշվում է $L$-ը։
3. `loss.backward()`-ը chain rule-ով հաշվում է յուրաքանչյուր սովորող պարամետրի gradient-ը։
4. AdamW-ն gradient-ների և իր պահպանված վիճակի հիման վրա թարմացնում է պարամետրերը։

Gradient-ը ցույց է տալիս, թե տվյալ կետում պարամետրի փոքր փոփոխությունն ինչպես է փոխում loss-ը։ Log-output-ի gradient-ը

$$
\frac{\partial L}{\partial z_i}=\frac{2}{B}(z_i-t_i).
$$

Պարզ gradient descent-ի գաղափարը կարելի է գրել

$$
\theta_{new}=\theta_{old}-\eta\nabla_\theta L.
$$

Մեր կոդում թարմացումը կատարում է AdamW-ն։ Ուսուցման loop-ի հիմնական տողերն են

```python
optimizer.zero_grad(set_to_none=True)
loss = loss_fn(wrapped(x_train[ids]).squeeze(1), targets[ids])
loss.backward()
optimizer.step()
```

`zero_grad`-ը մաքրում է նախորդ քայլի gradient-ները։ Backpropagation-ը chain rule-ով տարածում է ածանցյալները ելքից դեպի բոլոր նախորդ շերտերը։ PyTorch-ի autograd-ը պահպանում է դրա համար անհրաժեշտ հաշվարկային կապերը։ [Իրական ուսուցման loop](../src/train.py)

## 8. AdamW-ի գաղափարը և հավասարումները

AdamW-ն պահում է gradient-ների հարթեցված միջինը՝ $m_t$, և դրանց քառակուսիների հարթեցված միջինը՝ $v_t$։ Այդ վիճակը թույլ է տալիս պարամետրերի համար հարմարեցնել քայլի չափը։ Decoupled weight decay-ը առանձին նվազեցնում է պարամետրի մեծությունը։

Եթե $g_t=\nabla_\theta L_t$, ապա սովորական AdamW թարմացումը հետևյալն է։

$$
m_t=\beta_1m_{t-1}+(1-\beta_1)g_t,
$$

$$
v_t=\beta_2v_{t-1}+(1-\beta_2)g_t^2,
$$

$$
\hat m_t=\frac{m_t}{1-\beta_1^t},\qquad
\hat v_t=\frac{v_t}{1-\beta_2^t},
$$

$$
\theta_t=(1-\eta\lambda)\theta_{t-1}-\eta\frac{\hat m_t}{\sqrt{\hat v_t}+\epsilon}.
$$

Գործողությունները պարամետրերի վրա կատարվում են տարր առ տարր։ Ընտրված մոդելում $\eta=0.003$, $\lambda=0.0001$։ Կոդը օգտագործում է optimizer-ի լռելյայն $\beta_1=0.9$, $\beta_2=0.999$, $\epsilon=10^{-8}$ արժեքները։ Նույն param group-ին փոխանցված են բոլոր սովորող weights-ը և biases-ը։ [PyTorch AdamW](https://docs.pytorch.org/docs/2.9/generated/torch.optim.AdamW.html)

## 9. Batch, epoch և checkpoint

Batch-ը մի քայլում մշակվող օրինակների խումբն է։ Global batch-ը 128 է։ 29,755 train օրինակներից յուրաքանչյուր epoch-ում օգտագործվում է $232\times128=29,696$ օրինակ։ Վերջին չլրացած խմբի 59 օրինակները տվյալ epoch-ում հեռացվում են։ Ամեն epoch-ի նոր shuffle-ը կարող է փոխել այդ 59 օրինակների կազմը։

30 epoch-ը տալիս է 6,960 optimizer update։ Յուրաքանչյուր epoch-ից հետո հաշվվում է validation RMSE-ն, և պահվում է դրա նվազագույն արժեքի checkpoint-ը։ Բոլոր trial-երը կատարել են 30 epoch։ Ընտրված search մոդելի պահպանված checkpoint-ը ստացվել է 13-րդ epoch-ում։

Seed-ը վերահսկում է սկզբնական կշիռներն ու training shuffle-ը։ Scaling կրկնություններում training seed-երը 42, 43 և 44 են, իսկ տվյալների grouped split-ը նույնն է՝ split seed=42։

## 10. Ինչպե՞ս են gradient-ները միավորվում DDP-ում

Երկու rank-երը մշակում են 64-ական օրինակ։ Յուրաքանչյուր rank հաշվում է իր տեղային mean loss-ի gradient-ը՝ $g_0$ և $g_1$։ DDP-ի միջինացված gradient-ը

$$
g=\frac{g_0+g_1}{2}.
$$

Հավասար տեղային batch-երի համար

$$
\frac12\left(\frac1{64}\sum_{i\in B_0}\nabla\ell_i+
\frac1{64}\sum_{i\in B_1}\nabla\ell_i\right)
=\frac1{128}\sum_{i\in B_0\cup B_1}\nabla\ell_i.
$$

Այդ gradient-ով երկու գործընթացները կատարում են նույն optimizer update-ը։ Լողացող կետի reduction-ի հերթականությունը կարող է փոքր թվային տարբերություններ առաջացնել մեկ և երկու process-ի միջև։

Նույն կանոնը evaluation-ի համար կիրառվում է սխալների գումարներին և օրինակների քանակին։ Test MAE/RMSE-ն ստացվում է ամբողջ հավաքածուի ընդհանուր գումարներից։ [DDP-ի կոդը](../src/train.py), [PyTorch DDP](https://docs.pytorch.org/docs/2.9/generated/torch.nn.parallel.DistributedDataParallel.html)

## 11. Իրական checkpoint-ով մեկ կանխատեսման օրինակ

Օգտագործված input-ը `examples/artworks.csv`-ի պատկերավոր synthetic օրինակն է։ Այն ունի year=1980, area=2000 cm², artist=`Unknown artist`, technique=`lithograph`, իսկ signature և condition դաշտերը դատարկ են։ Օրինակի համար իրական աճուրդային վաճառքի գին սահմանված չէ։

Պահպանված train statistics-ով

$$
x_{year}=\frac{1980-1963.5888}{68.7419}\approx0.238736,
$$

$$
x_{area}=\frac{2000-2501.1572}{1848.0240}\approx-0.271185.
$$

Մնացած մուտքերը լրացվում են saved vocabulary-ի one-hot կանոններով։ Ընտրված ցանցի tensor չափերն են

| Փուլ | Չափ |
|---|---|
| Մուտքային batch | 1 × 410 |
| Առաջին թաքնված շերտ | 1 × 64 |
| Երկրորդ թաքնված շերտ | 1 × 64 |
| Log-output | 1 × 1 |

Պահպանված ցանցի առաջին նեյրոնի կշռված գումարն այս input-ի համար մոտ −0.131910 է, հետևաբար դրա ReLU ելքը 0 է։ Մյուս նեյրոններն ունեն իրենց սեփական կշիռները և ելքերը։ Ամբողջ ցանցը տալիս է

$$
z\approx4.4865003,\qquad
\hat y=\exp(4.4865003)-1\approx87.81\text{ EUR}.
$$

Սա saved model-ի իրական հաշվարկն է synthetic input-ի վրա։ Այդ input-ով ստացված գինը ծառայում է inference ընթացքը ցուցադրելուն։

Գործարկել նախագծի արմատից՝ ակտիվացված `.venv` միջավայրով։

```bash
python -m src.predict --model-dir models/best --input examples/artworks.csv --output /tmp/artwork-predictions.csv
```

Inference-ը բեռնում է պահպանված weights-ը և encoder-ը, հաշվում forward pass-ը և գրում գինը։ Այդ գործողության ընթացքում կշիռները մնում են արդեն սովորած արժեքներով։ [Prediction ծրագիր](../src/predict.py), [օրինակի CSV](../examples/artworks.csv)

## 12. Ինչպե՞ս են հաշվվում MAE-ն և RMSE-ն

$$
\operatorname{MAE}=\frac1N\sum_i|\hat y_i-y_i|,
$$

$$
\operatorname{RMSE}=\sqrt{\frac1N\sum_i(\hat y_i-y_i)^2}.
$$

MAE-ն բացարձակ գնային սխալի միջինն է։ RMSE-ն ավելի մեծ կշիռ է տալիս մեծ սխալներին։ Ընտրված search checkpoint-ի արդյունքները test N=6,236 օրինակների վրա MAE=101.077 EUR և RMSE=251.450 EUR են։ Դրանք տարբեր չափումներ են log-space training loss-ից։

Աճուրդային ամբողջ dataset-ի գները տատանվում են լայն միջակայքում։ Ընտրված մոդելի սխալների չափը նշանակում է, որ գնահատման գործնական կիրառելիությունը սահմանափակ է։ Train median=90 EUR հաստատուն reference-ը test-ում տալիս է MAE=123.604 EUR և RMSE=325.827 EUR։ Scaling մոդելների և search winner-ի բոլոր թվերը պահպանված են առանձին աղյուսակներով։ [Վերջնական գնահատում](../reports/final-evaluation.json), [median reference](../reports/median-reference.json), [scaling համեմատություն](../reports/comparison.md)

## 13. Պարամետրեր և hyperparameter-ներ

Պարամետրերը ցանցի սովորած weights-ն ու biases-ն են։ Hyperparameter-ները նախապես ընտրվող learning rate-ը, width-ը, weight decay-ը, batch size-ը և epoch-ների քանակն են։

Search-ը վեց random trial-ով փոփոխել է learning rate-ը, width-ը և weight decay-ը։ Յուրաքանչյուր trial-ի լավագույն epoch-ը ընտրվել է validation RMSE-ով։ Trial-ների վերջնական ընտրությունը ևս նույն validation չափանիշով է։ Test չափումները ստանալուց հետո ընտրված կարգավորումը չի փոխվել։

## 14. Կարճ պատասխաններ լրացուցիչ հարցերին

### Ինչո՞ւ MLP ընտրեցիք

Առաջադրանքն առաջարկում էր փոքր PyTorch ռեգրեսիոն ցանց և իրական DDP ուսուցում։ MLP-ն թույլ տվեց իրականացնել այդ մեխանիզմը և նույն պայմաններով չափել մեկ ու երկու հանգույցի տարբերությունը։ Ճշտության տեսանկյունից այլ մոդելների առավելությունը կամ թերությունը կպահանջեր լրացուցիչ համեմատություն։

### Ինչպե՞ս եք կանխատեսում նոր հեղինակի համար

Նոր հեղինակն ընդունում է artist unknown bucket-ը։ Ցանցը օգտվում է նաև տեխնիկայից, տարեթվից և մյուս հատկանիշներից։ Այդպիսի input-ների որակն առանձին ուսումնասիրության հարց է։

### Կարո՞ղ եք ցույց տալ գնի վրա յուրաքանչյուր հատկանիշի ազդեցությունը

Այս աշխատանքում պահպանված են ցանցի weights-ը և input encoding-ը։ Առանձին բացատրելիության վերլուծությունը հետագա քայլ է։ Թաքնված շերտերի փոխազդեցությունների պատճառով մեկ weight-ը ուղղակի EUR ազդեցություն չի ներկայացնում։

### Ի՞նչ է overfitting-ը և ինչպե՞ս եք հետևել դրան

Overfitting-ի դեպքում train օրինակների վրա բարելավումը չի փոխանցվում held-out օրինակներին։ Օգտագործել եմ grouped split, սահմանափակ ցանց, weight decay և validation-ով checkpoint ընտրություն։ Կոդը պահպանում է epoch-ների validation պատմությունը։ Validation չափանիշի կրկնվող օգտագործման ազդեցությունը սահմանափակող անկախ գնահատումը test մասն է։

### Ինչո՞ւ validation RMSE, եթե train loss-ը log-MSE է

Log-MSE-ն ընտրված differentiable ուսուցման նպատակն է։ Validation RMSE-ն checkpoint-ները համեմատում է սկզբնական EUR գնային միավորով։ Լավագույն validation epoch-ը կարող է լինել մինչև 30-րդը։

### Ինչո՞ւ վերջնական մոդելի սխալը baseline-ից ավելի բարձր է

Վեց random trial-ը պարամետրերի սահմանափակ ընտրանք է։ Ընտրվել է դրանց լավագույն validation արդյունքը։ Արդյունքները ցույց տվեցին, որ այդ որոնումը baseline-ի նկատմամբ ճշտության հաստատված բարելավում չի տվել։

### Ո՞րն է log-target-ի սահմանափակումը

Log-space MSE-ի օպտիմալ կանխատեսումը կապվում է պայմանական միջին log-target-ի հետ։ Հակադարձ փոխակերպումը տալիս է $\exp(E[\log(1+y)\mid x])-1$ մեծությունը։ Գների պայմանական տատանման դեպքում այն կարող է տարբերվել $E[y\mid x]$-ից։ Այդ պատճառով EUR-ով սխալները գնահատվել են առանձին։

### Ո՞րն է իրական տվյալների գլխավոր սահմանափակումը

Dataset-ը մեկ հարթակի տպագրական աճուրդների ընտրանք է։ Grouped random split-ը չափում է նոր artwork խմբերի վրա սխալը նույն ընտրանքի շրջանակում։ Ապագա տարիների վրա ընդհանրացումը պետք է ստուգել ժամանակագրական holdout-ով։

## 15. Որտե՞ղ ցույց տալ կոդը

| Հարց | Ֆայլ և անհրաժեշտ հատված |
|---|---|
| Ցանցի շերտերը | `src/train.py`, `model_for` |
| Loss-ը, optimizer-ը և update-ը | `src/train.py`, `targets`, `loss_fn`, training loop |
| One-hot և scaling-ը | `src/data.py`, `fit_features`, `transform` |
| Գնահատումը | `src/train.py`, `evaluate` |
| Prediction-ը | `src/predict.py` |
| Ընտրված hyperparameter-ները | `models/best/selection.json` |
| Վերջնական checkpoint-ի test-ը | `reports/final-evaluation.json` |

[Ամբողջական պաշտպանության խոսք](07-presentation-script.md), [PowerPoint ներկայացում](../presentation/defense-hy.pptx)
