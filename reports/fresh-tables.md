# Conversation comparisons

Forced accuracy counts every known reply. Macro averages family recall. Coverage counts known replies retained by the frozen filter. Selective accuracy uses retained known replies only. Outside cells show false accepts at the frozen cutoff and at approximately 80% family-balanced known coverage, in that order. Matched cutoffs are test diagnostics only.

The reference word model has a separate calibration in each study. The first study used shared chats alone. The exploratory studies recalibrated on four domains. The two additional Alpaca comparisons reuse the same known replies. Never sum across rows.

## fresh

| Source | Method | Correct | Macro | Coverage | Selective | Outside, frozen and matched |
|---|---|---:|---:|---:|---:|---|
| alpaca | background | 128/500 | 25.6% | 400/500 | 111/400 | DeepSeek 39/100 and 40/100, Qwen 70/100 and 70/100 |
| alpaca | base | 300/500 | 60.0% | 403/500 | 267/403 | DeepSeek 70/100 and 70/100, Qwen 69/100 and 69/100 |
| alpaca | specialist | 128/500 | 25.6% | 288/500 | 82/288 | DeepSeek 48/100 and 72/100, Qwen 73/100 and 87/100 |
| chatglm2-6b | background | 128/500 | 25.6% | 400/500 | 111/400 | chatglm2-6b 28/100 and 31/100 |
| chatglm2-6b | base | 300/500 | 60.0% | 403/500 | 267/403 | chatglm2-6b 71/100 and 71/100 |
| chatglm2-6b | specialist | 128/500 | 25.6% | 288/500 | 82/288 | chatglm2-6b 43/100 and 71/100 |
| domain | background | 387/1500 | 25.8% | 1119/1500 | 319/1119 |  |
| domain | base | 990/1500 | 66.0% | 1326/1500 | 916/1326 |  |
| domain | specialist | 387/1500 | 25.8% | 1084/1500 | 308/1084 |  |
| julis | background | 130/300 | 43.3% | 273/300 | 120/273 | DeepSeek 99/100 and 97/100 |
| julis | base | 171/300 | 57.0% | 185/300 | 129/185 | DeepSeek 95/100 and 100/100 |
| julis | specialist | 130/300 | 43.3% | 122/300 | 67/122 | DeepSeek 80/100 and 99/100 |
| memory | background | 191/400 | 47.8% | 344/400 | 174/344 |  |
| memory | base | 55/400 | 13.8% | 260/400 | 18/260 |  |
| memory | specialist | 191/400 | 47.8% | 149/400 | 72/149 |  |
| mer | background | 202/465 | 51.8% | 296/465 | 141/296 |  |
| mer | base | 205/465 | 46.7% | 178/465 | 127/178 |  |
| mer | specialist | 202/465 | 51.8% | 197/465 | 115/197 |  |
| phi-2 | background | 128/500 | 25.6% | 400/500 | 111/400 | phi-2 41/100 and 41/100 |
| phi-2 | base | 300/500 | 60.0% | 403/500 | 267/403 | phi-2 57/100 and 57/100 |
| phi-2 | specialist | 128/500 | 25.6% | 288/500 | 82/288 | phi-2 51/100 and 80/100 |
| plain | background | 622/731 | 56.9% | 604/731 | 528/604 | Grok 545/600 and 552/600 |
| plain | base | 244/731 | 46.7% | 558/731 | 217/558 | Grok 506/600 and 490/600 |
| plain | specialist | 622/731 | 56.9% | 609/731 | 556/609 | Grok 536/600 and 563/600 |
| reddgr | background | 512/600 | 85.3% | 476/600 | 422/476 |  |
| reddgr | base | 89/600 | 14.8% | 339/600 | 54/339 |  |
| reddgr | specialist | 512/600 | 85.3% | 366/600 | 347/366 |  |
| sensus | background | 2666/5304 | 33.8% | 5203/5304 | 2636/5203 | Qwen 869/884 and 731/884 |
| sensus | base | 3043/5304 | 48.0% | 4590/5304 | 2863/4590 | Qwen 842/884 and 830/884 |
| sensus | specialist | 2666/5304 | 33.8% | 4655/5304 | 2620/4655 | Qwen 564/884 and 480/884 |
| share | background | 692/731 | 92.1% | 615/731 | 595/615 | Grok 476/600 and 426/600 |
| share | base | 245/731 | 47.1% | 561/731 | 219/561 | Grok 505/600 and 488/600 |
| share | specialist | 692/731 | 92.1% | 640/731 | 628/640 | Grok 428/600 and 414/600 |

## fresh-transfer

| Source | Method | Correct | Macro | Coverage | Selective | Outside, frozen and matched |
|---|---|---:|---:|---:|---:|---|
| alpaca | base | 300/500 | 60.0% | 375/500 | 255/375 | DeepSeek 64/100 and 70/100, Qwen 63/100 and 69/100 |
| alpaca | reject | 290/500 | 58.0% | 349/500 | 226/349 | DeepSeek 30/100 and 47/100, Qwen 42/100 and 65/100 |
| alpaca | transfer | 290/500 | 58.0% | 341/500 | 231/341 | DeepSeek 57/100 and 72/100, Qwen 55/100 and 74/100 |
| chatglm2-6b | base | 300/500 | 60.0% | 375/500 | 255/375 | chatglm2-6b 60/100 and 71/100 |
| chatglm2-6b | reject | 290/500 | 58.0% | 349/500 | 226/349 | chatglm2-6b 22/100 and 37/100 |
| chatglm2-6b | transfer | 290/500 | 58.0% | 341/500 | 231/341 | chatglm2-6b 46/100 and 66/100 |
| domain | base | 990/1500 | 66.0% | 1277/1500 | 894/1277 |  |
| domain | reject | 944/1500 | 62.9% | 1202/1500 | 881/1202 |  |
| domain | transfer | 944/1500 | 62.9% | 1106/1500 | 821/1106 |  |
| interviewer | base | 1133/1247 | 90.9% | 1093/1247 | 1044/1093 |  |
| interviewer | reject | 1199/1247 | 96.2% | 966/1247 | 963/966 |  |
| interviewer | transfer | 1199/1247 | 96.2% | 1190/1247 | 1175/1190 |  |
| julis | base | 171/300 | 57.0% | 172/300 | 124/172 | DeepSeek 94/100 and 100/100 |
| julis | reject | 189/300 | 63.0% | 164/300 | 117/164 | DeepSeek 96/100 and 96/100 |
| julis | transfer | 189/300 | 63.0% | 168/300 | 120/168 | DeepSeek 88/100 and 92/100 |
| memory | base | 55/400 | 13.8% | 248/400 | 18/248 |  |
| memory | reject | 171/400 | 42.8% | 313/400 | 138/313 |  |
| memory | transfer | 171/400 | 42.8% | 179/400 | 83/179 |  |
| mer | base | 205/465 | 46.7% | 158/465 | 124/158 |  |
| mer | reject | 249/465 | 59.0% | 207/465 | 140/207 |  |
| mer | transfer | 249/465 | 59.0% | 304/465 | 197/304 |  |
| phi-2 | base | 300/500 | 60.0% | 375/500 | 255/375 | phi-2 48/100 and 57/100 |
| phi-2 | reject | 290/500 | 58.0% | 349/500 | 226/349 | phi-2 28/100 and 43/100 |
| phi-2 | transfer | 290/500 | 58.0% | 341/500 | 231/341 | phi-2 52/100 and 65/100 |
| plain | base | 244/731 | 46.7% | 518/731 | 213/518 | Grok 491/600 and 490/600 |
| plain | reject | 513/731 | 80.2% | 532/731 | 422/532 | Grok 492/600 and 486/600 |
| plain | transfer | 513/731 | 80.2% | 532/731 | 420/532 | Grok 494/600 and 479/600 |
| reddgr | base | 89/600 | 14.8% | 289/600 | 46/289 |  |
| reddgr | reject | 222/600 | 37.0% | 329/600 | 130/329 |  |
| reddgr | transfer | 222/600 | 37.0% | 338/600 | 126/338 |  |
| sensus | base | 3043/5304 | 48.0% | 4380/5304 | 2797/4380 | Qwen 827/884 and 830/884 |
| sensus | reject | 2964/5304 | 41.0% | 4897/5304 | 2829/4897 | Qwen 830/884 and 760/884 |
| sensus | transfer | 2964/5304 | 41.0% | 4129/5304 | 2713/4129 | Qwen 666/884 and 724/884 |
| share | base | 245/731 | 47.1% | 519/731 | 214/519 | Grok 489/600 and 488/600 |
| share | reject | 520/731 | 82.5% | 544/731 | 425/544 | Grok 450/600 and 434/600 |
| share | transfer | 520/731 | 82.5% | 556/731 | 439/556 | Grok 499/600 and 459/600 |

## fresh-balanced

| Source | Method | Correct | Macro | Coverage | Selective | Outside, frozen and matched |
|---|---|---:|---:|---:|---:|---|
| alpaca | base | 300/500 | 60.0% | 382/500 | 259/382 | DeepSeek 66/100 and 70/100, Qwen 67/100 and 69/100 |
| alpaca | reject | 270/500 | 54.0% | 342/500 | 212/342 | DeepSeek 30/100 and 43/100, Qwen 42/100 and 63/100 |
| alpaca | transfer | 270/500 | 54.0% | 319/500 | 213/319 | DeepSeek 56/100 and 71/100, Qwen 55/100 and 73/100 |
| chatglm2-6b | base | 300/500 | 60.0% | 382/500 | 259/382 | chatglm2-6b 65/100 and 71/100 |
| chatglm2-6b | reject | 270/500 | 54.0% | 342/500 | 212/342 | chatglm2-6b 22/100 and 36/100 |
| chatglm2-6b | transfer | 270/500 | 54.0% | 319/500 | 213/319 | chatglm2-6b 45/100 and 66/100 |
| domain | base | 990/1500 | 66.0% | 1290/1500 | 899/1290 |  |
| domain | reject | 897/1500 | 59.8% | 1181/1500 | 835/1181 |  |
| domain | transfer | 897/1500 | 59.8% | 1056/1500 | 764/1056 |  |
| interviewer | base | 1133/1247 | 90.9% | 1099/1247 | 1049/1099 |  |
| interviewer | reject | 1206/1247 | 96.7% | 974/1247 | 971/974 |  |
| interviewer | transfer | 1206/1247 | 96.7% | 1193/1247 | 1177/1193 |  |
| julis | base | 171/300 | 57.0% | 173/300 | 124/173 | DeepSeek 94/100 and 100/100 |
| julis | reject | 193/300 | 64.3% | 172/300 | 120/172 | DeepSeek 96/100 and 96/100 |
| julis | transfer | 193/300 | 64.3% | 170/300 | 122/170 | DeepSeek 85/100 and 90/100 |
| memory | base | 55/400 | 13.8% | 252/400 | 18/252 |  |
| memory | reject | 175/400 | 43.8% | 312/400 | 140/312 |  |
| memory | transfer | 175/400 | 43.8% | 182/400 | 87/182 |  |
| mer | base | 205/465 | 46.7% | 163/465 | 124/163 |  |
| mer | reject | 253/465 | 59.1% | 211/465 | 143/211 |  |
| mer | transfer | 253/465 | 59.1% | 318/465 | 206/318 |  |
| phi-2 | base | 300/500 | 60.0% | 382/500 | 259/382 | phi-2 49/100 and 57/100 |
| phi-2 | reject | 270/500 | 54.0% | 342/500 | 212/342 | phi-2 28/100 and 39/100 |
| phi-2 | transfer | 270/500 | 54.0% | 319/500 | 213/319 | phi-2 54/100 and 69/100 |
| plain | base | 244/731 | 46.7% | 529/731 | 214/529 | Grok 492/600 and 490/600 |
| plain | reject | 535/731 | 81.7% | 549/731 | 450/549 | Grok 495/600 and 481/600 |
| plain | transfer | 535/731 | 81.7% | 572/731 | 466/572 | Grok 497/600 and 468/600 |
| reddgr | base | 89/600 | 14.8% | 304/600 | 49/304 |  |
| reddgr | reject | 245/600 | 40.8% | 337/600 | 147/337 |  |
| reddgr | transfer | 245/600 | 40.8% | 337/600 | 138/337 |  |
| sensus | base | 3043/5304 | 48.0% | 4448/5304 | 2819/4448 | Qwen 833/884 and 830/884 |
| sensus | reject | 2925/5304 | 40.2% | 4905/5304 | 2798/4905 | Qwen 831/884 and 765/884 |
| sensus | transfer | 2925/5304 | 40.2% | 4135/5304 | 2694/4135 | Qwen 643/884 and 699/884 |
| share | base | 245/731 | 47.1% | 531/731 | 216/531 | Grok 491/600 and 488/600 |
| share | reject | 558/731 | 84.6% | 560/731 | 469/560 | Grok 456/600 and 434/600 |
| share | transfer | 558/731 | 84.6% | 588/731 | 490/588 | Grok 505/600 and 438/600 |
