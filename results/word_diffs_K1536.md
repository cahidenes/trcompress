# Where the reference model wins and loses (word level), sliding-window context 1536 tokens


## flores_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.074 bpb overall (+8.4% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 9.4 | 8.02 | 8.57 | +6.4 | +8% |
| common (>=20x in set) | 28.1 | 4.17 | 4.53 | +7.9 | +16% |
| first mention | 39.7 | 8.85 | 9.74 | +9.1 | +57% |
| has q/w/x (foreign) | 0.5 | 9.85 | 10.01 | +1.5 | +0% |
| long word (>=12 chars) | 6.9 | 9.62 | 10.52 | +8.5 | +10% |
| mid (2-19x) | 42.0 | 6.64 | 7.29 | +8.9 | +44% |
| number | 1.8 | 10.94 | 10.53 | -3.9 | -1% |
| punct only | 0.1 | 8.18 | 8.62 | +5.1 | +0% |
| rare (1x in set) | 28.0 | 9.42 | 10.34 | +8.9 | +41% |
| repeat mention | 58.4 | 5.28 | 5.76 | +8.3 | +45% |
| sentence start | 7.2 | 10.16 | 10.88 | +6.7 | +8% |
| short word (<=3 chars) | 15.5 | 4.50 | 4.73 | +4.8 | +6% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| ve | 1104 | +156 | 2.9 | 3.0 |
| genellikle | 64 | +152 | 6.3 | 8.7 |
| küçük | 52 | +129 | 6.2 | 8.7 |
| için | 343 | +129 | 2.0 | 2.3 |
| bir | 984 | +124 | 2.9 | 3.0 |
| söyledi | 33 | +109 | 2.1 | 5.5 |
| ile | 126 | +104 | 4.4 | 5.2 |
| veya | 158 | +92 | 5.3 | 5.8 |
| Bu | 160 | +84 | 4.2 | 4.7 |
| yardımcı | 22 | +76 | 2.0 | 5.4 |
| özellikle | 30 | +75 | 7.7 | 10.2 |
| olan | 169 | +74 | 2.6 | 3.0 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| 133m/s;300m/s | 1 | -27 | 74.3 | 47.1 |
| Gripen | 1 | -23 | 26.3 | 3.4 |
| Gourley | 1 | -22 | 25.7 | 4.0 |
| Siant-Georges | 1 | -22 | 57.3 | 35.8 |
| iş | 16 | -20 | 7.9 | 6.7 |
| kolay | 22 | -20 | 5.4 | 4.4 |
| Jr | 4 | -19 | 9.5 | 4.7 |
| Ur | 1 | -19 | 26.6 | 8.0 |
| baş | 9 | -18 | 8.5 | 6.5 |
| Bir | 43 | -17 | 5.6 | 5.2 |
| bulunan | 49 | -17 | 4.7 | 4.4 |
| 56 | 3 | -16 | 14.2 | 8.7 |

## law_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.088 bpb overall (+18.2% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 14.5 | 2.96 | 3.89 | +23.9 | +18% |
| common (>=20x in set) | 35.9 | 2.23 | 2.67 | +16.4 | +21% |
| first mention | 20.6 | 5.81 | 7.35 | +21.0 | +42% |
| has q/w/x (foreign) | 0.0 | 8.26 | 7.05 | -17.2 | -0% |
| long word (>=12 chars) | 6.8 | 4.92 | 6.08 | +19.1 | +10% |
| mid (2-19x) | 48.2 | 3.51 | 4.38 | +19.8 | +56% |
| number | 5.6 | 3.68 | 4.08 | +9.9 | +3% |
| punct only | 0.1 | 0.42 | 0.94 | +55.8 | +0% |
| rare (1x in set) | 10.1 | 6.62 | 8.13 | +18.6 | +20% |
| repeat mention | 73.7 | 2.67 | 3.23 | +17.3 | +55% |
| sentence start | 6.0 | 2.86 | 3.86 | +25.9 | +8% |
| short word (<=3 chars) | 13.7 | 2.84 | 3.31 | +14.2 | +9% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| ve | 450 | +157 | 2.0 | 2.4 |
| ile | 120 | +138 | 2.1 | 3.2 |
| ilgili | 80 | +93 | 3.1 | 4.2 |
| üçüncü | 19 | +50 | 2.6 | 5.3 |
| veya | 105 | +50 | 3.5 | 4.0 |
| belirtilen | 22 | +48 | 2.0 | 4.2 |
| yarıyıl | 31 | +43 | 3.5 | 4.9 |
| MADDE | 145 | +41 | 0.4 | 0.7 |
| yabancı | 18 | +41 | 5.2 | 7.5 |
| Resmî | 35 | +40 | 0.9 | 2.0 |
| şeklinde | 11 | +39 | 1.0 | 4.6 |
| dikkate | 13 | +39 | 2.3 | 5.3 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Müsteşarlık | 11 | -31 | 8.6 | 5.8 |
| bu | 87 | -28 | 4.0 | 3.7 |
| Kurum | 15 | -26 | 6.2 | 4.5 |
| ders | 64 | -22 | 3.6 | 3.2 |
| yürütür | 13 | -19 | 3.5 | 2.0 |
| fıkrasında | 33 | -18 | 1.8 | 1.3 |
| sınav | 26 | -13 | 4.2 | 3.7 |
| Kuruma | 13 | -13 | 4.2 | 3.2 |
| YÖK | 13 | -12 | 7.1 | 6.1 |
| 14/C | 4 | -12 | 6.8 | 3.9 |
| 14/B | 4 | -12 | 6.0 | 3.1 |
| satış | 5 | -10 | 8.6 | 6.5 |

## lit_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.073 bpb overall (+6.5% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 9.3 | 8.27 | 8.66 | +4.4 | +6% |
| common (>=20x in set) | 33.7 | 5.39 | 5.64 | +4.4 | +14% |
| first mention | 34.1 | 12.46 | 13.55 | +8.1 | +62% |
| has q/w/x (foreign) | 0.0 | 15.47 | 14.89 | -3.9 | -0% |
| long word (>=12 chars) | 4.2 | 14.79 | 15.78 | +6.3 | +7% |
| mid (2-19x) | 40.7 | 8.74 | 9.31 | +6.2 | +39% |
| number | 0.9 | 10.10 | 9.68 | -4.4 | -1% |
| punct only | 1.4 | 3.42 | 3.86 | +11.3 | +1% |
| rare (1x in set) | 23.4 | 13.49 | 14.69 | +8.2 | +47% |
| repeat mention | 63.6 | 6.72 | 7.07 | +5.0 | +38% |
| sentence start | 12.7 | 9.38 | 9.83 | +4.6 | +9% |
| short word (<=3 chars) | 16.6 | 5.84 | 5.96 | +2.0 | +3% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Kategori:Ömer | 33 | +220 | 17.4 | 24.0 |
| ile | 162 | +141 | 3.6 | 4.4 |
| Fakat | 88 | +129 | 5.6 | 7.1 |
| da | 171 | +108 | 4.2 | 4.8 |
| küçük | 52 | +103 | 7.8 | 9.8 |
| vardı | 39 | +93 | 3.9 | 6.3 |
| Bu | 177 | +91 | 5.2 | 5.7 |
| gibi | 262 | +81 | 2.9 | 3.2 |
| kadar | 163 | +80 | 2.5 | 3.0 |
| sordu | 23 | +76 | 4.5 | 7.8 |
| de | 225 | +76 | 4.2 | 4.5 |
| hikayeleri | 33 | +71 | 3.9 | 6.0 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Ben | 146 | -62 | 5.9 | 5.4 |
| Ankaragücü | 21 | -57 | 9.2 | 6.5 |
| kupa | 31 | -44 | 9.4 | 8.0 |
| Tayfur | 38 | -42 | 7.1 | 5.9 |
| Sadri | 46 | -34 | 6.1 | 5.4 |
| O | 90 | -34 | 6.0 | 5.6 |
| Mıstık | 12 | -32 | 9.2 | 6.5 |
| görüşme | 46 | -32 | 3.4 | 2.8 |
| şimdi | 56 | -32 | 8.8 | 8.2 |
| ne | 229 | -30 | 5.2 | 5.1 |
| Namık | 16 | -30 | 8.2 | 6.3 |
| On | 12 | -28 | 8.7 | 6.3 |

## mfa_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.069 bpb overall (+15.7% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 36.1 | 3.54 | 4.16 | +14.9 | +38% |
| common (>=20x in set) | 21.6 | 1.24 | 1.31 | +5.3 | +3% |
| first mention | 32.9 | 5.88 | 7.11 | +17.3 | +68% |
| has q/w/x (foreign) | 1.1 | 2.22 | 1.89 | -17.5 | -1% |
| long word (>=12 chars) | 7.7 | 4.84 | 5.90 | +17.9 | +14% |
| mid (2-19x) | 47.0 | 3.13 | 3.82 | +18.1 | +55% |
| number | 6.3 | 2.34 | 2.26 | -3.5 | -1% |
| punct only | 4.5 | 0.32 | 0.20 | -57.7 | -1% |
| rare (1x in set) | 20.6 | 6.15 | 7.41 | +17.0 | +44% |
| repeat mention | 56.2 | 1.90 | 2.25 | +15.6 | +33% |
| sentence start | 5.6 | 2.85 | 3.49 | +18.4 | +6% |
| short word (<=3 chars) | 11.3 | 2.77 | 3.07 | +9.8 | +6% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| yönelik | 12 | +42 | 1.4 | 4.9 |
| ve | 144 | +29 | 1.9 | 2.1 |
| No | 35 | +24 | 1.0 | 1.7 |
| Husilerin | 4 | +22 | 7.7 | 13.2 |
| Suriye | 11 | +21 | 3.6 | 5.5 |
| Seman | 3 | +18 | 5.8 | 11.7 |
| yaralılara | 8 | +14 | 1.2 | 3.0 |
| Ağaoğlu | 3 | +14 | 5.7 | 10.5 |
| Suriye’nin | 3 | +14 | 5.2 | 9.7 |
| Forumu’na | 5 | +13 | 4.9 | 7.6 |
| tesisi | 3 | +13 | 1.9 | 6.4 |
| Muhtırası’na | 2 | +13 | 6.5 | 13.1 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| biraraya | 21 | -23 | 2.9 | 1.8 |
| Wadephul | 1 | -19 | 24.4 | 5.1 |
| Doha | 17 | -19 | 2.7 | 1.5 |
| Başbakan | 6 | -18 | 6.7 | 3.7 |
| Botchorishvili | 1 | -15 | 33.6 | 18.3 |
| Sibiha | 1 | -12 | 30.8 | 19.2 |
| Sayın | 31 | -11 | 3.9 | 3.5 |
| Stoianoglo’yu | 1 | -10 | 27.6 | 17.3 |
| eş | 2 | -10 | 16.2 | 11.3 |
| mfagallery | 80 | -9 | 1.0 | 0.8 |
| diliyoruz | 15 | -8 | 2.5 | 1.9 |
| Bueno | 1 | -8 | 15.5 | 7.5 |

## news_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.081 bpb overall (+11.0% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 14.6 | 6.01 | 6.64 | +9.4 | +13% |
| common (>=20x in set) | 16.9 | 3.47 | 3.92 | +11.6 | +11% |
| first mention | 42.3 | 7.42 | 8.46 | +12.3 | +61% |
| has q/w/x (foreign) | 0.2 | 8.78 | 8.63 | -1.7 | -0% |
| long word (>=12 chars) | 9.0 | 7.13 | 8.04 | +11.3 | +11% |
| mid (2-19x) | 50.8 | 5.22 | 5.88 | +11.1 | +46% |
| number | 3.1 | 8.32 | 8.27 | -0.6 | -0% |
| punct only | 0.2 | 4.28 | 3.97 | -8.0 | -0% |
| rare (1x in set) | 28.9 | 7.89 | 8.96 | +11.9 | +43% |
| repeat mention | 54.4 | 4.39 | 4.90 | +10.4 | +39% |
| sentence start | 8.2 | 9.06 | 9.71 | +6.6 | +7% |
| short word (<=3 chars) | 14.1 | 4.10 | 4.44 | +7.7 | +7% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| DEM | 16 | +80 | 4.7 | 9.7 |
| ve | 469 | +73 | 2.6 | 2.7 |
| söyledi | 23 | +62 | 2.6 | 5.3 |
| yönelik | 19 | +54 | 3.1 | 5.9 |
| siyasi | 21 | +52 | 6.5 | 9.0 |
| toplumsal | 20 | +52 | 5.3 | 7.9 |
| dikkat | 16 | +50 | 1.5 | 4.6 |
| da | 87 | +48 | 2.5 | 3.0 |
| bir | 228 | +46 | 2.6 | 2.8 |
| için | 81 | +45 | 2.2 | 2.8 |
| ile | 27 | +42 | 3.6 | 5.2 |
| bağımsız | 19 | +40 | 7.6 | 9.8 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Filcams-CGIL | 2 | -31 | 25.7 | 10.2 |
| FAST-Confsal | 2 | -27 | 29.1 | 15.7 |
| 2 | 11 | -22 | 7.5 | 5.5 |
| 1 | 13 | -18 | 5.8 | 4.4 |
| Fahimi | 2 | -16 | 9.7 | 1.7 |
| 13.15-13.35 | 1 | -14 | 23.2 | 9.4 |
| Kirmanckî | 5 | -13 | 7.0 | 4.4 |
| Solitaire | 1 | -13 | 26.4 | 13.7 |
| AEK | 7 | -13 | 8.0 | 6.2 |
| elektrifikasyon | 5 | -12 | 7.4 | 4.9 |
| Thunberg | 8 | -12 | 4.4 | 2.9 |
| edildi | 9 | -12 | 2.2 | 0.9 |

## parl_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.109 bpb overall (+13.7% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 18.6 | 3.57 | 4.58 | +22.1 | +21% |
| common (>=20x in set) | 37.1 | 3.42 | 3.97 | +13.8 | +22% |
| first mention | 28.8 | 8.54 | 10.01 | +14.7 | +46% |
| has q/w/x (foreign) | 0.0 | 21.28 | 21.10 | -0.9 | -0% |
| long word (>=12 chars) | 8.0 | 6.61 | 7.74 | +14.6 | +10% |
| mid (2-19x) | 40.3 | 6.27 | 7.31 | +14.2 | +46% |
| number | 4.0 | 6.69 | 6.89 | +3.0 | +1% |
| punct only | 0.4 | 0.43 | 1.28 | +66.4 | +0% |
| rare (1x in set) | 18.2 | 9.19 | 10.72 | +14.2 | +30% |
| repeat mention | 66.8 | 4.51 | 5.22 | +13.7 | +52% |
| sentence start | 7.4 | 7.16 | 8.33 | +14.1 | +10% |
| short word (<=3 chars) | 15.6 | 4.16 | 4.59 | +9.3 | +7% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Üniversitesi | 251 | +279 | 0.0 | 1.1 |
| BAŞKAN | 57 | +232 | 1.1 | 5.2 |
| İYİ | 68 | +231 | 3.2 | 6.6 |
| milyar | 96 | +221 | 1.0 | 3.3 |
| ve | 841 | +196 | 2.8 | 3.1 |
| Yönetim | 329 | +183 | 0.0 | 0.6 |
| Mikrofon | 11 | +174 | 4.5 | 20.3 |
| Sayın | 248 | +173 | 4.1 | 4.8 |
| sıralarından | 99 | +156 | 0.3 | 1.9 |
| Buyurun | 16 | +151 | 3.2 | 12.7 |
| Devamla | 28 | +151 | 0.6 | 6.0 |
| YOL | 52 | +132 | 0.8 | 3.4 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| YENİ | 52 | -37 | 7.5 | 6.8 |
| Bartin | 2 | -33 | 38.6 | 22.0 |
| bu | 408 | -32 | 4.3 | 4.3 |
| 3 | 28 | -30 | 7.4 | 6.4 |
| Bakanlar | 14 | -26 | 10.1 | 8.2 |
| 292 | 3 | -21 | 12.3 | 5.2 |
| 1 | 73 | -21 | 4.3 | 4.0 |
| çalkarasının | 2 | -19 | 26.5 | 16.9 |
| cevap | 15 | -19 | 3.6 | 2.3 |
| eğitim | 57 | -17 | 4.9 | 4.6 |
| kurum | 11 | -16 | 7.1 | 5.6 |
| 2 | 51 | -16 | 3.2 | 2.9 |

## talk_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.042 bpb overall (+4.3% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 13.8 | 7.49 | 7.72 | +3.0 | +9% |
| common (>=20x in set) | 27.5 | 4.49 | 4.66 | +3.7 | +14% |
| first mention | 35.0 | 10.87 | 11.63 | +6.5 | +76% |
| has q/w/x (foreign) | 0.5 | 16.91 | 15.26 | -10.8 | -2% |
| long word (>=12 chars) | 6.6 | 13.00 | 13.54 | +4.0 | +10% |
| mid (2-19x) | 41.9 | 7.53 | 7.92 | +4.9 | +46% |
| number | 6.3 | 7.86 | 7.30 | -7.7 | -10% |
| punct only | 0.5 | 10.19 | 9.25 | -10.1 | -1% |
| rare (1x in set) | 23.9 | 11.65 | 12.41 | +6.1 | +51% |
| repeat mention | 58.2 | 5.78 | 5.99 | +3.6 | +35% |
| sentence start | 8.7 | 10.98 | 11.22 | +2.2 | +6% |
| short word (<=3 chars) | 17.8 | 4.98 | 5.05 | +1.3 | +3% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| da | 172 | +83 | 3.1 | 3.5 |
| ile | 71 | +64 | 4.4 | 5.3 |
| şeklinde | 25 | +64 | 5.9 | 8.5 |
| değildir | 26 | +60 | 4.0 | 6.3 |
| TanrıvereMesaj | 34 | +58 | 1.3 | 3.0 |
| tarihi | 22 | +53 | 5.6 | 8.0 |
| ise | 36 | +47 | 3.7 | 5.0 |
| Ayrıca | 20 | +47 | 7.0 | 9.3 |
| Khutuckmsj | 12 | +40 | 18.5 | 21.9 |
| de | 154 | +40 | 3.6 | 3.9 |
| maddenin | 27 | +35 | 7.0 | 8.3 |
| geliyor | 12 | +34 | 4.5 | 7.3 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| UTC | 286 | -176 | 1.1 | 0.5 |
| seksen | 19 | -46 | 9.5 | 7.1 |
| 𐰇𐱅𐰚𐰤 | 4 | -40 | 42.0 | 32.0 |
| Utku | 41 | -37 | 4.1 | 3.2 |
| Flesier | 11 | -37 | 12.0 | 8.7 |
| https://tr.wikipedia.org/w/index.php?title=Kullan%C4%B1c%C4%B1_mesaj:Gadir&diff=prev&oldid=30365842 | 1 | -32 | 130.4 | 98.5 |
| LEHCESİ | 2 | -31 | 23.6 | 8.0 |
| bu | 206 | -31 | 4.9 | 4.8 |
| Kadıköylümesaj | 4 | -29 | 20.4 | 13.0 |
| sürdürmektedir.2003:E2:B70C:9600:9561:E094:55D7:A226 | 1 | -29 | 178.1 | 148.9 |
| mesaj | 55 | -28 | 3.9 | 3.4 |
| Gorkem80 | 5 | -28 | 17.5 | 11.8 |

## talk_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.049 bpb overall (+5.3% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 10.2 | 10.41 | 10.59 | +1.7 | +4% |
| common (>=20x in set) | 22.8 | 4.24 | 4.57 | +7.1 | +17% |
| first mention | 36.8 | 10.64 | 11.19 | +4.9 | +48% |
| has q/w/x (foreign) | 0.9 | 13.18 | 12.26 | -7.5 | -2% |
| long word (>=12 chars) | 8.3 | 10.86 | 11.38 | +4.6 | +10% |
| mid (2-19x) | 49.9 | 6.81 | 7.22 | +5.7 | +49% |
| number | 2.2 | 17.43 | 16.73 | -4.2 | -4% |
| punct only | 1.0 | 5.83 | 5.63 | -3.6 | -0% |
| rare (1x in set) | 24.1 | 11.35 | 12.02 | +5.6 | +38% |
| repeat mention | 60.0 | 5.31 | 5.70 | +7.0 | +56% |
| sentence start | 7.9 | 10.85 | 11.55 | +6.1 | +13% |
| short word (<=3 chars) | 16.8 | 4.65 | 4.84 | +3.9 | +7% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| bir | 298 | +79 | 2.6 | 2.8 |
| bağımsız | 36 | +68 | 7.2 | 9.1 |
| da | 132 | +67 | 2.7 | 3.2 |
| Merhaba | 45 | +62 | 6.5 | 7.9 |
| değişiklik | 28 | +62 | 7.3 | 9.5 |
| Oluşturduğunuz | 8 | +55 | 10.9 | 17.8 |
| için | 126 | +49 | 1.5 | 1.9 |
| ilgili | 37 | +48 | 2.9 | 4.2 |
| sayfanın | 11 | +47 | 6.7 | 11.0 |
| YZ | 10 | +44 | 6.3 | 10.7 |
| ile | 47 | +43 | 4.2 | 5.1 |
| gerekçesiyle | 21 | +42 | 7.4 | 9.4 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| mw.loader.load('/w/index.php?title=Kullanıcı:İmmortalance/js/CatCheck2.js&action=raw&ctype=text/javascript | 1 | -81 | 204.1 | 122.8 |
| https://tr.wikipedia.org/w/index.php?title=Kullan%C4%B1c%C4%B1%3AErkufo%2Fdeneme_tahtas%C4%B1&wvprov=sticky-header | 1 | -34 | 177.5 | 144.0 |
| Special:SetEntitySchemaLabelDescriptionAliases | 1 | -31 | 74.8 | 44.2 |
| şunlardır | 10 | -28 | 8.9 | 6.1 |
| https://tr.wikipedia.org/wiki/Kullanıcı:Bertan02/Cemal_Deniz | 1 | -26 | 72.5 | 46.2 |
| hazırladım | 13 | -26 | 6.7 | 4.7 |
| kaynak | 37 | -24 | 5.2 | 4.5 |
| phab:T447666 | 1 | -23 | 72.9 | 49.5 |
| Hostikka | 1 | -23 | 29.3 | 6.6 |
| sil | 6 | -22 | 4.4 | 0.7 |
| Cerrina | 12 | -22 | 3.7 | 1.9 |
| https://accobams.org/wp-content/uploads/2022/03/ACCOBAMS_ConservingWDP_web_2022.pdf | 1 | -22 | 135.2 | 113.7 |

## wiki_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: -0.019 bpb overall (-2.5% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 25.4 | 6.79 | 6.57 | -3.3 | +35% |
| common (>=20x in set) | 24.1 | 3.13 | 3.15 | +0.7 | -3% |
| first mention | 34.9 | 9.51 | 9.27 | -2.6 | +53% |
| has q/w/x (foreign) | 0.9 | 7.38 | 5.99 | -23.2 | +8% |
| long word (>=12 chars) | 5.8 | 8.93 | 9.00 | +0.8 | -3% |
| mid (2-19x) | 42.0 | 5.93 | 6.01 | +1.4 | -22% |
| number | 7.4 | 8.01 | 6.72 | -19.2 | +61% |
| punct only | 2.5 | 3.04 | 2.78 | -9.5 | +4% |
| rare (1x in set) | 23.9 | 10.38 | 9.99 | -4.0 | +60% |
| repeat mention | 55.1 | 4.36 | 4.41 | +1.2 | -18% |
| sentence start | 11.5 | 8.62 | 8.01 | -7.7 | +45% |
| short word (<=3 chars) | 15.2 | 4.14 | 3.96 | -4.7 | +18% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| ile | 152 | +100 | 3.1 | 3.8 |
| Kültür | 35 | +79 | 3.6 | 5.9 |
| uygulama | 43 | +76 | 3.8 | 5.5 |
| Bu | 98 | +60 | 4.4 | 5.0 |
| Tarihi | 31 | +55 | 1.6 | 3.4 |
| Dünya | 26 | +55 | 2.3 | 4.4 |
| Atakay | 31 | +55 | 1.8 | 3.5 |
| tarihi | 21 | +53 | 3.6 | 6.1 |
| Önol | 13 | +53 | 2.8 | 6.9 |
| Rifat | 6 | +44 | 3.1 | 10.4 |
| olmuştur | 29 | +44 | 4.3 | 5.8 |
| Seçki | 5 | +42 | 17.8 | 26.3 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Torino | 62 | -115 | 3.9 | 2.1 |
| di | 51 | -104 | 3.3 | 1.3 |
| http://nsportal.ru/shkola/rodnoy-yazyk-i-literatura/library/2014/12/26/uluschu-ertemden-ondar-daryma-kish-chalaaevich | 1 | -102 | 234.3 | 132.2 |
| Can | 96 | -101 | 2.9 | 1.8 |
| 左遷至藍關示姪孫湘 | 1 | -71 | 137.1 | 66.0 |
| in | 35 | -69 | 4.5 | 2.5 |
| Semin | 16 | -63 | 13.9 | 10.0 |
| arşivlendi | 42 | -62 | 2.4 | 0.9 |
| Milano | 152 | -61 | 2.1 | 1.7 |
| u(y,t)=Ucos⁡h/δcoshh/δ2(cos2h/δ+sinh2h/δ)ℜ{W+W∗−itanhh/δtan⁡h/δ(W−W∗)},W=cosh[(1+i)(h−y)/δ]eiωt | 1 | -56 | 280.3 | 223.9 |
| Garzanti | 13 | -45 | 5.5 | 2.0 |
| 1994 | 32 | -43 | 5.5 | 4.1 |

## wiki_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.022 bpb overall (+3.2% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 16.4 | 6.07 | 5.88 | -3.2 | -17% |
| common (>=20x in set) | 31.7 | 3.58 | 3.73 | +4.0 | +26% |
| first mention | 26.0 | 8.37 | 8.74 | +4.2 | +54% |
| has q/w/x (foreign) | 0.7 | 8.55 | 6.95 | -23.0 | -6% |
| long word (>=12 chars) | 5.9 | 7.87 | 8.03 | +1.9 | +5% |
| mid (2-19x) | 43.7 | 5.64 | 5.93 | +5.0 | +72% |
| number | 6.3 | 7.06 | 6.45 | -9.4 | -21% |
| punct only | 3.1 | 1.86 | 1.63 | -14.2 | -4% |
| rare (1x in set) | 15.3 | 9.15 | 9.46 | +3.3 | +27% |
| repeat mention | 64.7 | 4.36 | 4.56 | +4.3 | +71% |
| sentence start | 6.3 | 8.23 | 8.46 | +2.7 | +8% |
| short word (<=3 chars) | 14.5 | 4.04 | 4.16 | +3.0 | +10% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| ile | 190 | +126 | 4.2 | 4.9 |
| bellek | 77 | +110 | 4.0 | 5.4 |
| ise | 136 | +93 | 2.2 | 2.9 |
| Dünya | 41 | +79 | 2.4 | 4.3 |
| ve | 850 | +79 | 2.8 | 2.9 |
| doğrudan | 27 | +74 | 7.0 | 9.7 |
| buyruk | 58 | +69 | 6.6 | 7.8 |
| mücadele | 39 | +64 | 1.5 | 3.1 |
| yer | 80 | +58 | 2.3 | 3.0 |
| her | 114 | +58 | 5.2 | 5.7 |
| ilk | 113 | +54 | 3.6 | 4.0 |
| arasında | 71 | +52 | 1.4 | 2.1 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| önceden | 106 | -95 | 5.5 | 4.6 |
| uçastok | 4 | -80 | 35.4 | 15.4 |
| buyruğu | 27 | -70 | 9.0 | 6.4 |
| otnosjaščihsja | 1 | -56 | 65.5 | 9.8 |
| 1 | 53 | -51 | 4.7 | 3.8 |
| mufassal | 5 | -47 | 14.9 | 5.5 |
| saatler | 10 | -44 | 5.5 | 1.1 |
| kazandı | 57 | -44 | 2.6 | 1.8 |
| https://www.academia.edu/2282537/Alle_origini_del_dibattito_sulla_nascita_dellarte_tardoantica._Riflessi_nella_critica_italiana | 1 | -41 | 82.8 | 42.1 |
| Riegl | 35 | -41 | 3.7 | 2.5 |
| Kaynakça | 44 | -40 | 3.8 | 2.9 |
| 8 | 25 | -40 | 7.7 | 6.1 |

## wiki_tr_new

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.033 bpb overall (+4.3% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 14.6 | 7.58 | 7.17 | -5.7 | -22% |
| common (>=20x in set) | 28.8 | 3.97 | 4.20 | +5.5 | +24% |
| first mention | 31.6 | 8.59 | 9.02 | +4.7 | +49% |
| has q/w/x (foreign) | 1.1 | 8.05 | 6.83 | -18.0 | -5% |
| long word (>=12 chars) | 7.6 | 8.09 | 8.65 | +6.6 | +16% |
| mid (2-19x) | 44.8 | 6.22 | 6.57 | +5.3 | +57% |
| number | 4.9 | 8.56 | 7.80 | -9.7 | -13% |
| punct only | 1.5 | 2.01 | 2.01 | +0.4 | +0% |
| rare (1x in set) | 20.0 | 9.14 | 9.58 | +4.7 | +32% |
| repeat mention | 62.1 | 4.91 | 5.20 | +5.5 | +65% |
| sentence start | 5.7 | 8.00 | 8.20 | +2.5 | +4% |
| short word (<=3 chars) | 16.3 | 4.06 | 4.13 | +1.9 | +5% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| ile | 189 | +112 | 3.9 | 4.5 |
| bir | 798 | +102 | 2.8 | 2.9 |
| için | 282 | +96 | 1.8 | 2.1 |
| ise | 111 | +93 | 2.5 | 3.4 |
| ya | 92 | +73 | 5.3 | 6.1 |
| veri | 72 | +69 | 5.4 | 6.4 |
| her | 103 | +69 | 5.4 | 6.1 |
| Üniversitesi | 31 | +67 | 1.2 | 3.4 |
| yonganın | 21 | +65 | 7.0 | 10.1 |
| tek | 88 | +65 | 6.5 | 7.3 |
| buyruk | 49 | +62 | 7.3 | 8.6 |
| biçimde | 38 | +62 | 2.9 | 4.5 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Khailany | 3 | -59 | 30.7 | 11.0 |
| dokunuş | 22 | -57 | 6.3 | 3.7 |
| Rixner | 12 | -52 | 16.5 | 12.2 |
| yüzde | 77 | -52 | 2.5 | 1.9 |
| 495469456 | 2 | -42 | 31.4 | 10.6 |
| buyruğu | 10 | -36 | 9.3 | 5.7 |
| yalnız | 20 | -33 | 11.3 | 9.7 |
| Kaynakça | 16 | -32 | 6.0 | 4.0 |
| Burger | 13 | -30 | 6.1 | 3.8 |
| the | 57 | -30 | 1.7 | 1.1 |
| The | 62 | -30 | 2.6 | 2.2 |
| Vezne | 6 | -29 | 12.6 | 7.7 |
