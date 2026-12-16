# Where the reference model wins and loses (word level)


## flores_en

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: -0.077 bpb overall (-10.0% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 8.2 | 6.67 | 5.64 | -18.1 | +18% |
| common (>=20x in set) | 50.9 | 3.33 | 3.11 | -7.0 | +24% |
| first mention | 19.6 | 8.33 | 7.48 | -11.5 | +36% |
| has q/w/x (foreign) | 9.2 | 5.56 | 4.99 | -11.5 | +11% |
| long word (>=12 chars) | 1.8 | 9.70 | 8.66 | -12.0 | +4% |
| mid (2-19x) | 36.8 | 6.17 | 5.55 | -11.1 | +49% |
| number | 1.5 | 8.70 | 7.59 | -14.6 | +3% |
| punct only | 0.1 | 7.69 | 7.60 | -1.1 | +0% |
| rare (1x in set) | 10.8 | 9.37 | 8.34 | -12.3 | +24% |
| repeat mention | 78.8 | 4.23 | 3.88 | -9.2 | +60% |
| sentence start | 5.6 | 7.94 | 8.32 | +4.5 | -4% |
| short word (<=3 chars) | 36.4 | 2.93 | 2.75 | -6.7 | +14% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| The | 416 | +155 | 2.9 | 3.2 |
| In | 93 | +55 | 4.4 | 5.0 |
| It | 72 | +49 | 4.4 | 5.0 |
| Some | 27 | +20 | 6.7 | 7.4 |
| Although | 16 | +18 | 7.9 | 9.1 |
| During | 15 | +16 | 7.2 | 8.2 |
| A | 47 | +14 | 5.5 | 5.8 |
| Italy's | 5 | +14 | 10.3 | 13.1 |
| Estonia | 2 | +14 | 6.8 | 13.6 |
| One | 17 | +13 | 6.7 | 7.4 |
| former | 7 | +13 | 7.9 | 9.8 |
| turn | 5 | +13 | 4.2 | 6.7 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| the | 2561 | -442 | 1.8 | 1.7 |
| in | 895 | -286 | 3.1 | 2.8 |
| a | 908 | -229 | 3.0 | 2.7 |
| to | 1138 | -130 | 1.5 | 1.4 |
| with | 266 | -108 | 3.2 | 2.8 |
| and | 1153 | -103 | 2.7 | 2.7 |
| for | 318 | -91 | 3.1 | 2.8 |
| by | 236 | -79 | 3.1 | 2.8 |
| it | 173 | -77 | 3.6 | 3.2 |
| their | 144 | -76 | 3.5 | 3.0 |
| as | 278 | -70 | 3.1 | 2.9 |
| also | 98 | -68 | 6.1 | 5.4 |

## flores_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.096 bpb overall (+10.3% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 9.4 | 8.48 | 9.31 | +8.9 | +10% |
| common (>=20x in set) | 28.1 | 4.35 | 4.82 | +9.8 | +16% |
| first mention | 39.7 | 9.24 | 10.35 | +10.7 | +54% |
| has q/w/x (foreign) | 0.5 | 10.28 | 10.81 | +4.9 | +0% |
| long word (>=12 chars) | 6.9 | 10.11 | 11.25 | +10.2 | +10% |
| mid (2-19x) | 42.0 | 6.98 | 7.84 | +10.9 | +44% |
| number | 1.8 | 11.29 | 11.05 | -2.1 | -1% |
| punct only | 0.1 | 8.68 | 8.27 | -4.9 | -0% |
| rare (1x in set) | 28.0 | 9.82 | 10.98 | +10.6 | +40% |
| repeat mention | 58.4 | 5.53 | 6.18 | +10.4 | +46% |
| sentence start | 7.2 | 10.67 | 12.01 | +11.2 | +12% |
| short word (<=3 chars) | 15.5 | 4.66 | 4.98 | +6.4 | +6% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| ve | 1104 | +298 | 2.9 | 3.2 |
| Bu | 160 | +191 | 4.2 | 5.4 |
| genellikle | 64 | +182 | 6.6 | 9.4 |
| için | 343 | +177 | 2.0 | 2.5 |
| bir | 984 | +137 | 3.0 | 3.1 |
| veya | 158 | +133 | 5.3 | 6.1 |
| küçük | 52 | +132 | 6.5 | 9.0 |
| söyledi | 33 | +131 | 1.9 | 5.9 |
| olan | 169 | +109 | 2.7 | 3.4 |
| sahiptir | 29 | +88 | 2.9 | 5.9 |
| yardımcı | 22 | +80 | 2.0 | 5.7 |
| ile | 126 | +79 | 4.7 | 5.4 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| XDR-TB | 2 | -45 | 28.8 | 6.3 |
| yapılabildi | 1 | -33 | 50.4 | 17.6 |
| gelmekteydi | 2 | -31 | 26.9 | 11.2 |
| Zelanda'yla | 1 | -29 | 41.7 | 12.3 |
| iş | 16 | -29 | 8.5 | 6.7 |
| yok | 9 | -28 | 7.2 | 4.1 |
| Havayolları'nın | 1 | -28 | 37.1 | 9.1 |
| maçta | 2 | -27 | 18.2 | 4.8 |
| Bobek | 2 | -27 | 25.5 | 12.2 |
| üniversitedeki | 1 | -26 | 41.8 | 15.3 |
| Üniversitesi'nden | 1 | -26 | 30.1 | 3.7 |
| Hokuriku | 1 | -26 | 46.7 | 20.6 |

## law_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.158 bpb overall (+25.3% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 14.5 | 3.83 | 5.81 | +34.1 | +21% |
| common (>=20x in set) | 35.9 | 2.72 | 3.72 | +26.8 | +27% |
| first mention | 20.6 | 6.09 | 8.00 | +23.8 | +29% |
| has q/w/x (foreign) | 0.0 | 8.72 | 7.33 | -19.0 | -0% |
| long word (>=12 chars) | 6.8 | 5.89 | 7.80 | +24.5 | +10% |
| mid (2-19x) | 48.2 | 4.14 | 5.66 | +26.9 | +54% |
| number | 5.6 | 5.48 | 6.74 | +18.6 | +5% |
| punct only | 0.1 | 0.82 | 2.35 | +65.2 | +0% |
| rare (1x in set) | 10.1 | 6.99 | 8.81 | +20.7 | +14% |
| repeat mention | 73.7 | 3.29 | 4.49 | +26.7 | +66% |
| sentence start | 6.0 | 3.82 | 6.32 | +39.6 | +11% |
| short word (<=3 chars) | 13.7 | 3.27 | 4.06 | +19.5 | +8% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| MADDE | 145 | +508 | 2.0 | 5.5 |
| ile | 120 | +197 | 2.3 | 3.9 |
| ve | 450 | +196 | 2.4 | 2.8 |
| ilgili | 80 | +120 | 3.8 | 5.3 |
| Yönetmeliğin | 48 | +119 | 1.5 | 4.0 |
| yarıyıl | 31 | +111 | 3.6 | 7.2 |
| üncü | 29 | +90 | 0.9 | 4.0 |
| olarak | 84 | +89 | 1.6 | 2.6 |
| Aynı | 51 | +89 | 2.8 | 4.5 |
| Resmî | 35 | +85 | 2.6 | 5.1 |
| AKTS | 24 | +82 | 5.9 | 9.3 |
| aşağıdaki | 56 | +82 | 1.3 | 2.8 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| yararlanamaz | 2 | -36 | 20.4 | 2.5 |
| uzatılabilir | 5 | -26 | 7.9 | 2.6 |
| NO | 2 | -26 | 13.6 | 0.7 |
| bu | 87 | -23 | 4.3 | 4.0 |
| sınıftan | 5 | -23 | 8.5 | 3.8 |
| Şirketler | 13 | -23 | 8.9 | 7.2 |
| pazar | 1 | -22 | 23.3 | 0.8 |
| Cumhuriyeti | 3 | -22 | 11.4 | 4.0 |
| dolmaması | 1 | -22 | 37.1 | 15.6 |
| haftasına | 1 | -21 | 33.0 | 11.8 |
| 10 | 10 | -21 | 6.6 | 4.5 |
| Nuh | 3 | -20 | 20.4 | 13.6 |

## lit_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.123 bpb overall (+9.6% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 9.3 | 10.20 | 11.36 | +10.2 | +11% |
| common (>=20x in set) | 33.7 | 6.14 | 6.66 | +7.8 | +17% |
| first mention | 34.1 | 13.19 | 14.68 | +10.1 | +50% |
| has q/w/x (foreign) | 0.0 | 18.53 | 19.45 | +4.7 | +0% |
| long word (>=12 chars) | 4.2 | 16.49 | 18.03 | +8.5 | +6% |
| mid (2-19x) | 40.7 | 9.68 | 10.74 | +9.9 | +42% |
| number | 0.9 | 15.14 | 17.40 | +13.0 | +2% |
| punct only | 1.4 | 4.82 | 5.76 | +16.3 | +1% |
| rare (1x in set) | 23.4 | 14.29 | 15.90 | +10.2 | +37% |
| repeat mention | 63.6 | 7.62 | 8.37 | +9.0 | +47% |
| sentence start | 12.7 | 10.63 | 11.62 | +8.5 | +12% |
| short word (<=3 chars) | 16.6 | 6.20 | 6.47 | +4.2 | +4% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| mdash | 648 | +349 | 4.2 | 4.8 |
| ile | 162 | +215 | 3.7 | 5.0 |
| Yusuf | 188 | +175 | 4.5 | 5.4 |
| Bu | 177 | +155 | 5.2 | 6.1 |
| Fakat | 88 | +152 | 6.5 | 8.2 |
| da | 171 | +151 | 4.3 | 5.1 |
| günü | 114 | +143 | 2.0 | 3.2 |
| Mecnun | 34 | +130 | 5.6 | 9.4 |
| Turanlı'nın | 43 | +128 | 4.4 | 7.4 |
| de | 225 | +125 | 4.3 | 4.8 |
| Kategori:Ömer | 33 | +117 | 31.6 | 35.1 |
| küçük | 52 | +110 | 8.0 | 10.2 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| riy&acirc;ziyedir | 1 | -63 | 68.1 | 4.9 |
| tape:3556 | 1 | -61 | 65.2 | 3.8 |
| Sen | 36 | -61 | 7.3 | 5.6 |
| tape:3414 | 1 | -58 | 58.5 | 0.7 |
| tape:3406 | 1 | -57 | 65.8 | 9.0 |
| ama | 46 | -54 | 8.7 | 7.5 |
| Gülter'le | 2 | -50 | 44.9 | 20.2 |
| Odyakmaz’ın | 1 | -43 | 51.5 | 8.7 |
| yaniiii:))para | 1 | -42 | 92.3 | 50.2 |
| tape:3648 | 1 | -38 | 59.8 | 21.8 |
| indi | 3 | -36 | 18.4 | 6.5 |
| Ateş'e | 2 | -35 | 27.6 | 10.0 |

## mfa_en

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: -0.085 bpb overall (-19.3% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 31.1 | 4.34 | 3.39 | -28.1 | +54% |
| common (>=20x in set) | 46.4 | 1.82 | 1.59 | -14.1 | +19% |
| first mention | 18.4 | 6.83 | 5.61 | -21.8 | +41% |
| has q/w/x (foreign) | 6.5 | 3.65 | 3.16 | -15.6 | +6% |
| long word (>=12 chars) | 2.8 | 6.28 | 5.44 | -15.4 | +4% |
| mid (2-19x) | 36.2 | 4.35 | 3.54 | -22.9 | +54% |
| number | 4.6 | 4.61 | 4.24 | -8.5 | +3% |
| punct only | 3.2 | 1.00 | 0.86 | -16.6 | +1% |
| rare (1x in set) | 9.6 | 7.30 | 6.01 | -21.5 | +23% |
| repeat mention | 73.8 | 2.53 | 2.12 | -19.0 | +55% |
| sentence start | 3.7 | 5.55 | 5.90 | +5.8 | -2% |
| short word (<=3 chars) | 32.5 | 1.80 | 1.57 | -14.8 | +14% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| 2026 | 63 | +24 | 5.9 | 6.2 |
| No | 35 | +23 | 5.8 | 6.4 |
| Participation | 8 | +20 | 12.4 | 14.9 |
| text-align | 40 | +14 | 1.3 | 1.7 |
| 231 | 1 | +14 | 0.2 | 14.1 |
| Second | 8 | +11 | 3.2 | 4.6 |
| November | 47 | +11 | 1.5 | 1.8 |
| kinsmen | 2 | +11 | 6.3 | 11.6 |
| Committee | 6 | +11 | 2.1 | 3.8 |
| Mehmet | 3 | +11 | 6.5 | 10.0 |
| Saudi | 12 | +10 | 2.8 | 3.7 |
| Cross-Regional | 6 | +10 | 4.4 | 6.1 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| the | 475 | -125 | 1.1 | 0.9 |
| Türkiye | 50 | -116 | 6.0 | 3.7 |
| Allah’s | 8 | -60 | 14.8 | 7.2 |
| Fidan | 68 | -58 | 1.7 | 0.8 |
| Minister | 115 | -50 | 3.1 | 2.7 |
| H.E | 15 | -48 | 9.0 | 5.8 |
| Hakan | 68 | -45 | 3.5 | 2.8 |
| Neculaescu | 2 | -44 | 39.7 | 17.7 |
| Yaşar | 6 | -42 | 14.4 | 7.3 |
| extend | 11 | -40 | 7.5 | 3.9 |
| Regarding | 37 | -38 | 5.4 | 4.4 |
| to | 115 | -37 | 1.2 | 0.9 |

## mfa_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.135 bpb overall (+22.4% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 36.1 | 4.47 | 5.75 | +22.4 | +40% |
| common (>=20x in set) | 21.6 | 2.43 | 3.26 | +25.3 | +16% |
| first mention | 32.9 | 6.32 | 7.81 | +19.1 | +43% |
| has q/w/x (foreign) | 1.1 | 3.39 | 3.07 | -10.4 | -0% |
| long word (>=12 chars) | 7.7 | 5.81 | 7.42 | +21.7 | +11% |
| mid (2-19x) | 47.0 | 3.84 | 5.09 | +24.6 | +51% |
| number | 6.3 | 4.20 | 5.03 | +16.5 | +5% |
| punct only | 4.5 | 1.06 | 0.96 | -11.0 | -0% |
| rare (1x in set) | 20.6 | 6.55 | 8.18 | +19.9 | +29% |
| repeat mention | 56.2 | 2.84 | 3.92 | +27.7 | +53% |
| sentence start | 5.6 | 4.83 | 7.52 | +35.8 | +13% |
| short word (<=3 chars) | 11.3 | 3.29 | 4.33 | +23.9 | +10% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| No | 35 | +179 | 3.9 | 9.0 |
| 2026 | 62 | +157 | 4.5 | 7.0 |
| Hk | 35 | +132 | 1.9 | 5.7 |
| mfagallery | 80 | +104 | 5.1 | 6.4 |
| Bakanımız | 62 | +87 | 4.1 | 5.5 |
| Sayın | 31 | +78 | 5.3 | 7.8 |
| marjında | 18 | +63 | 3.5 | 7.0 |
| ve | 144 | +59 | 2.0 | 2.5 |
| yönelik | 12 | +45 | 1.4 | 5.2 |
| Bölgelerarası | 6 | +38 | 3.1 | 9.4 |
| Meydana | 8 | +38 | 6.9 | 11.6 |
| İsrail’in | 9 | +37 | 6.3 | 10.4 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Neculaescu | 2 | -38 | 35.3 | 16.5 |
| Komisyonu’nun | 1 | -28 | 32.5 | 4.1 |
| padding | 40 | -25 | 1.6 | 1.0 |
| Başbakan | 6 | -23 | 9.0 | 5.1 |
| ziyaret | 2 | -23 | 12.3 | 1.0 |
| Barrack’ı | 2 | -22 | 21.5 | 10.5 |
| Türklerinin | 3 | -22 | 10.3 | 3.0 |
| 0 | 80 | -19 | 0.6 | 0.3 |
| 236 | 1 | -19 | 19.0 | 0.3 |
| Wadephul | 1 | -17 | 23.2 | 6.3 |
| Büyükelçiliğimiz | 1 | -17 | 20.2 | 3.5 |
| gerçekleştirecektir | 3 | -17 | 9.8 | 4.3 |

## news_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.129 bpb overall (+15.2% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 14.6 | 6.81 | 8.09 | +15.8 | +16% |
| common (>=20x in set) | 16.9 | 3.85 | 4.54 | +15.2 | +10% |
| first mention | 42.3 | 7.88 | 9.27 | +15.0 | +51% |
| has q/w/x (foreign) | 0.2 | 8.68 | 10.16 | +14.5 | +0% |
| long word (>=12 chars) | 9.0 | 8.04 | 9.44 | +14.8 | +11% |
| mid (2-19x) | 50.8 | 5.90 | 7.08 | +16.7 | +52% |
| number | 3.1 | 9.73 | 10.43 | +6.7 | +2% |
| punct only | 0.2 | 4.57 | 4.69 | +2.5 | +0% |
| rare (1x in set) | 28.9 | 8.38 | 9.79 | +14.4 | +36% |
| repeat mention | 54.4 | 5.04 | 6.02 | +16.3 | +47% |
| sentence start | 8.2 | 10.58 | 11.99 | +11.7 | +10% |
| short word (<=3 chars) | 14.1 | 4.59 | 5.14 | +10.8 | +7% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| ve | 469 | +105 | 2.7 | 3.0 |
| DEM | 16 | +91 | 6.2 | 11.9 |
| 2026 | 30 | +88 | 8.1 | 11.0 |
| söyledi | 23 | +82 | 2.6 | 6.2 |
| bir | 228 | +71 | 2.6 | 2.9 |
| toplumsal | 20 | +67 | 6.1 | 9.4 |
| tenha | 5 | +66 | 11.7 | 24.8 |
| Parti | 17 | +64 | 0.9 | 4.7 |
| bağımsız | 19 | +56 | 8.1 | 11.1 |
| hak | 36 | +55 | 4.8 | 6.4 |
| dikkat | 16 | +53 | 1.9 | 5.3 |
| yönelik | 19 | +50 | 3.4 | 6.0 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| FAST-Confsal | 2 | -66 | 57.2 | 24.1 |
| Otizmliydi | 1 | -37 | 63.0 | 25.7 |
| Saksonya-Anhalt | 3 | -36 | 27.2 | 15.3 |
| Kirmanckî | 5 | -34 | 16.8 | 10.0 |
| Filcams-CGIL | 2 | -31 | 27.8 | 12.3 |
| var | 18 | -29 | 6.4 | 4.8 |
| CA | 5 | -28 | 34.3 | 28.6 |
| Adelante | 1 | -27 | 43.4 | 16.4 |
| oluşmadığını | 1 | -27 | 34.4 | 7.6 |
| suçlayan | 1 | -25 | 29.0 | 3.9 |
| Yakalı | 1 | -24 | 41.7 | 17.5 |
| 24 | 6 | -23 | 12.1 | 8.2 |

## parl_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.153 bpb overall (+17.0% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 18.6 | 4.19 | 5.79 | +27.6 | +23% |
| common (>=20x in set) | 37.1 | 3.92 | 4.88 | +19.6 | +28% |
| first mention | 28.8 | 8.98 | 10.75 | +16.5 | +40% |
| has q/w/x (foreign) | 0.0 | 20.07 | 19.77 | -1.5 | -0% |
| long word (>=12 chars) | 8.0 | 7.31 | 9.12 | +19.9 | +11% |
| mid (2-19x) | 40.3 | 6.81 | 8.20 | +16.9 | +44% |
| number | 4.0 | 7.78 | 8.56 | +9.1 | +2% |
| punct only | 0.4 | 1.23 | 2.25 | +45.5 | +0% |
| rare (1x in set) | 18.2 | 9.66 | 11.50 | +16.0 | +26% |
| repeat mention | 66.8 | 5.04 | 6.15 | +18.0 | +58% |
| sentence start | 7.4 | 8.17 | 9.88 | +17.3 | +10% |
| short word (<=3 chars) | 15.6 | 4.57 | 5.14 | +11.1 | +7% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| sıralarından | 99 | +662 | 1.9 | 8.6 |
| Yönetim | 329 | +500 | 0.1 | 1.6 |
| Sayın | 248 | +472 | 5.3 | 7.2 |
| Üniversitesi | 251 | +412 | 0.2 | 1.8 |
| İYİ | 68 | +343 | 5.3 | 10.4 |
| Merkezî | 308 | +308 | 0.6 | 1.6 |
| milletvekilleri | 112 | +282 | 4.1 | 6.6 |
| milyar | 96 | +281 | 1.1 | 4.0 |
| Kesin | 163 | +276 | 0.5 | 2.2 |
| BAŞKAN | 57 | +275 | 3.2 | 8.0 |
| alkışlar | 100 | +259 | 0.9 | 3.5 |
| 2025 | 181 | +244 | 1.5 | 2.8 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| YENİ | 52 | -150 | 16.0 | 13.1 |
| 1 | 73 | -42 | 5.1 | 4.5 |
| çalkarasının | 2 | -41 | 39.9 | 19.6 |
| alacağım | 6 | -39 | 7.9 | 1.4 |
| seslenebiliyorsam | 1 | -38 | 45.5 | 7.1 |
| 3 | 28 | -37 | 8.2 | 6.8 |
| Bakanlar | 14 | -37 | 11.4 | 8.7 |
| Ankara'yı | 1 | -36 | 43.7 | 8.2 |
| Sorduğumuz | 1 | -33 | 42.9 | 10.3 |
| açıklanmıyor | 1 | -31 | 36.0 | 4.8 |
| Bartin | 2 | -29 | 35.5 | 21.0 |
| oynanmaz | 2 | -28 | 21.9 | 7.7 |

## talk_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.089 bpb overall (+7.9% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 13.8 | 8.78 | 9.54 | +8.0 | +14% |
| common (>=20x in set) | 27.5 | 5.14 | 5.53 | +7.1 | +15% |
| first mention | 35.0 | 11.49 | 12.59 | +8.7 | +53% |
| has q/w/x (foreign) | 0.5 | 20.11 | 19.93 | -0.9 | -0% |
| long word (>=12 chars) | 6.6 | 15.17 | 16.73 | +9.3 | +14% |
| mid (2-19x) | 41.9 | 8.49 | 9.37 | +9.4 | +51% |
| number | 6.3 | 9.78 | 9.59 | -2.0 | -2% |
| punct only | 0.5 | 11.32 | 10.56 | -7.2 | -1% |
| rare (1x in set) | 23.9 | 12.33 | 13.47 | +8.4 | +37% |
| repeat mention | 58.2 | 6.68 | 7.31 | +8.5 | +50% |
| sentence start | 8.7 | 12.60 | 13.71 | +8.0 | +13% |
| short word (<=3 chars) | 17.8 | 5.46 | 5.64 | +3.2 | +4% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| TanrıvereMesaj | 34 | +197 | 13.8 | 19.6 |
| Takabeg | 15 | +97 | 21.8 | 28.3 |
| da | 172 | +91 | 3.3 | 3.8 |
| şeklinde | 25 | +78 | 6.3 | 9.4 |
| ki | 63 | +78 | 7.0 | 8.2 |
| tarihi | 22 | +71 | 5.6 | 8.8 |
| değildir | 26 | +67 | 4.5 | 7.0 |
| ansiklopedik | 15 | +65 | 11.9 | 16.2 |
| bl | 10 | +63 | 17.8 | 24.1 |
| Atatürk | 30 | +62 | 5.1 | 7.2 |
| ise | 36 | +57 | 4.1 | 5.7 |
| Utku | 41 | +57 | 8.2 | 9.5 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| UTC | 286 | -347 | 2.6 | 1.4 |
| mesaj | 55 | -80 | 8.8 | 7.4 |
| http://tiyatroyun.blogspot.com/2007/04/akpli-tiyatro-eletirmeni-sibel-arslan.html | 1 | -65 | 191.6 | 126.8 |
| Sprache | 3 | -61 | 22.4 | 2.2 |
| http://www.haber7.com/haber/20111027/Depremde-olu-sayisi-500u-asti.php | 1 | -53 | 142.4 | 89.7 |
| Ingilizce | 2 | -40 | 33.2 | 13.0 |
| bakınca.--RapsarEfendim | 1 | -39 | 67.1 | 27.7 |
| 1919 | 2 | -38 | 23.6 | 4.5 |
| çalışmalar...Vikipedist | 2 | -37 | 32.2 | 13.8 |
| anladığıyla | 1 | -37 | 47.5 | 10.9 |
| yapıcı | 3 | -36 | 21.7 | 9.8 |
| 09.14 | 2 | -35 | 29.2 | 11.9 |

## talk_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.068 bpb overall (+6.4% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 10.2 | 12.13 | 12.46 | +2.6 | +6% |
| common (>=20x in set) | 22.8 | 4.91 | 5.37 | +8.6 | +18% |
| first mention | 36.8 | 11.14 | 11.97 | +7.0 | +52% |
| has q/w/x (foreign) | 0.9 | 14.51 | 13.66 | -6.3 | -1% |
| long word (>=12 chars) | 8.3 | 12.43 | 13.28 | +6.4 | +12% |
| mid (2-19x) | 49.9 | 8.03 | 8.55 | +6.1 | +44% |
| number | 2.2 | 20.68 | 20.16 | -2.6 | -2% |
| punct only | 1.0 | 6.67 | 6.82 | +2.2 | +0% |
| rare (1x in set) | 24.1 | 11.87 | 12.83 | +7.5 | +40% |
| repeat mention | 60.0 | 6.49 | 6.97 | +6.9 | +49% |
| sentence start | 7.9 | 12.12 | 13.26 | +8.6 | +15% |
| short word (<=3 chars) | 16.8 | 5.12 | 5.37 | +4.5 | +7% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Merhaba | 45 | +151 | 9.2 | 12.6 |
| bir | 298 | +89 | 2.7 | 3.0 |
| bağımsız | 36 | +83 | 9.0 | 11.3 |
| değişiklik | 28 | +73 | 8.6 | 11.2 |
| YZ | 10 | +70 | 7.2 | 14.2 |
| da | 132 | +68 | 2.8 | 3.3 |
| SSS | 10 | +68 | 6.3 | 13.0 |
| çatışması | 34 | +65 | 0.9 | 2.8 |
| çıkar | 41 | +64 | 7.3 | 8.9 |
| 2026 | 14 | +50 | 4.9 | 8.4 |
| yapay | 19 | +47 | 7.7 | 10.1 |
| sayfanın | 11 | +46 | 8.5 | 12.7 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| 50px|left|alt=|link | 8 | -89 | 60.4 | 49.2 |
| Cerrina | 12 | -87 | 13.4 | 6.1 |
| mw.loader.load('/w/index.php?title=Kullanıcı:İmmortalance/js/CatCheck2.js&action=raw&ctype=text/javascript | 1 | -85 | 211.8 | 126.8 |
| rigenerativa | 3 | -51 | 22.9 | 5.8 |
| libero | 3 | -45 | 18.4 | 3.3 |
| Pedagogia | 12 | -44 | 7.9 | 4.2 |
| Ambiente | 3 | -42 | 18.6 | 4.7 |
| Monferrato | 6 | -41 | 8.2 | 1.4 |
| una | 6 | -40 | 8.7 | 2.0 |
| Soukou | 2 | -39 | 26.4 | 6.9 |
| chimiche | 3 | -38 | 13.9 | 1.1 |
| Steineriana | 9 | -36 | 12.7 | 8.7 |

## wiki_en

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: -0.125 bpb overall (-16.9% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 18.7 | 7.47 | 6.00 | -24.4 | +35% |
| common (>=20x in set) | 48.5 | 3.28 | 2.90 | -13.0 | +23% |
| first mention | 19.3 | 9.50 | 7.90 | -20.2 | +39% |
| has q/w/x (foreign) | 8.3 | 5.97 | 5.13 | -16.4 | +9% |
| long word (>=12 chars) | 2.3 | 10.29 | 8.57 | -20.1 | +5% |
| mid (2-19x) | 34.5 | 6.35 | 5.38 | -17.8 | +42% |
| number | 4.2 | 8.42 | 7.08 | -18.8 | +7% |
| punct only | 1.8 | 4.53 | 4.29 | -5.8 | +1% |
| rare (1x in set) | 11.1 | 10.93 | 9.02 | -21.1 | +27% |
| repeat mention | 74.7 | 4.22 | 3.66 | -15.2 | +53% |
| sentence start | 5.0 | 7.28 | 6.97 | -4.4 | +2% |
| short word (<=3 chars) | 33.1 | 2.97 | 2.58 | -15.1 | +16% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| The | 465 | +103 | 3.2 | 3.4 |
| In | 155 | +73 | 4.3 | 4.8 |
| 2024 | 8 | +40 | 4.2 | 9.2 |
| A | 62 | +40 | 5.4 | 6.0 |
| Beyoncé | 58 | +33 | 4.4 | 5.0 |
| administrative | 13 | +32 | 9.4 | 11.9 |
| eup | 36 | +30 | 3.7 | 4.5 |
| midibus | 8 | +24 | 3.9 | 6.9 |
| major | 22 | +24 | 5.5 | 6.6 |
| ASCAP | 3 | +21 | 0.9 | 8.0 |
| 2025 | 7 | +19 | 9.4 | 12.1 |
| This | 48 | +17 | 4.3 | 4.6 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| the | 3098 | -706 | 1.7 | 1.5 |
| and | 1452 | -298 | 2.9 | 2.7 |
| in | 1089 | -292 | 2.6 | 2.3 |
| of | 1550 | -285 | 1.1 | 0.9 |
| a | 718 | -232 | 2.8 | 2.5 |
| to | 961 | -183 | 1.6 | 1.4 |
| myeon | 76 | -149 | 3.7 | 1.8 |
| at | 229 | -146 | 4.0 | 3.4 |
| with | 313 | -133 | 3.4 | 3.0 |
| from | 293 | -132 | 3.1 | 2.7 |
| Complete | 26 | -123 | 7.6 | 2.8 |
| for | 341 | -111 | 3.1 | 2.8 |

## wiki_en_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: -0.121 bpb overall (-16.8% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 19.6 | 7.60 | 6.09 | -24.9 | +38% |
| common (>=20x in set) | 46.0 | 3.08 | 2.74 | -12.5 | +20% |
| first mention | 18.4 | 9.88 | 8.29 | -19.2 | +38% |
| has q/w/x (foreign) | 9.0 | 5.64 | 4.84 | -16.4 | +9% |
| long word (>=12 chars) | 2.9 | 10.28 | 8.51 | -20.8 | +7% |
| mid (2-19x) | 36.4 | 6.69 | 5.63 | -18.9 | +50% |
| number | 4.6 | 6.78 | 5.91 | -14.7 | +5% |
| punct only | 3.3 | 2.94 | 2.75 | -7.0 | +1% |
| rare (1x in set) | 9.8 | 11.28 | 9.43 | -19.6 | +23% |
| repeat mention | 73.7 | 4.25 | 3.66 | -16.0 | +56% |
| sentence start | 4.2 | 7.35 | 7.13 | -3.1 | +1% |
| short word (<=3 chars) | 31.9 | 2.74 | 2.46 | -11.6 | +12% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| The | 506 | +96 | 3.2 | 3.4 |
| In | 184 | +85 | 4.0 | 4.5 |
| 2025 | 33 | +63 | 5.8 | 7.8 |
| 2024 | 27 | +48 | 6.8 | 8.5 |
| Pseudodiploexochus | 35 | +37 | 4.8 | 5.9 |
| Agnara | 29 | +31 | 2.8 | 3.8 |
| On | 36 | +25 | 4.7 | 5.4 |
| Milk | 2 | +23 | 7.3 | 18.9 |
| MLFA | 9 | +22 | 2.8 | 5.3 |
| found | 29 | +22 | 2.8 | 3.5 |
| Flirt | 2 | +20 | 9.0 | 18.9 |
| 1977 | 7 | +19 | 4.8 | 7.5 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| the | 2735 | -680 | 1.7 | 1.4 |
| and | 1545 | -377 | 2.8 | 2.5 |
| in | 1202 | -301 | 2.4 | 2.1 |
| was | 567 | -194 | 2.2 | 1.9 |
| PTr-PMSD | 19 | -181 | 22.3 | 12.8 |
| to | 828 | -181 | 1.5 | 1.2 |
| a | 854 | -174 | 2.5 | 2.3 |
| References | 68 | -166 | 6.1 | 3.6 |
| of | 1411 | -159 | 1.1 | 1.0 |
| with | 392 | -158 | 2.7 | 2.3 |
| for | 400 | -150 | 2.6 | 2.2 |
| on | 359 | -139 | 3.0 | 2.6 |

## wiki_tr

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.016 bpb overall (+1.8% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 25.4 | 7.82 | 7.94 | +1.5 | +23% |
| common (>=20x in set) | 24.1 | 3.78 | 3.93 | +4.0 | +28% |
| first mention | 34.9 | 10.12 | 10.19 | +0.7 | +20% |
| has q/w/x (foreign) | 0.9 | 8.21 | 6.88 | -19.4 | -9% |
| long word (>=12 chars) | 5.8 | 9.66 | 10.29 | +6.2 | +27% |
| mid (2-19x) | 42.0 | 6.68 | 7.12 | +6.1 | +137% |
| number | 7.4 | 9.30 | 8.20 | -13.4 | -61% |
| punct only | 2.5 | 5.01 | 5.28 | +5.2 | +5% |
| rare (1x in set) | 23.9 | 11.03 | 10.98 | -0.5 | -9% |
| repeat mention | 55.1 | 5.12 | 5.45 | +6.0 | +136% |
| sentence start | 11.5 | 9.78 | 9.59 | -2.0 | -17% |
| short word (<=3 chars) | 15.2 | 4.74 | 4.71 | -0.6 | -3% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Atakay | 31 | +224 | 1.4 | 8.6 |
| ile | 152 | +100 | 3.4 | 4.1 |
| miazma | 32 | +95 | 9.4 | 12.4 |
| İstanbul | 505 | +90 | 1.6 | 1.8 |
| ve | 957 | +83 | 3.2 | 3.3 |
| uygulama | 43 | +81 | 3.9 | 5.8 |
| Tarihi | 31 | +81 | 1.6 | 4.2 |
| bir | 399 | +79 | 2.8 | 3.0 |
| Bu | 98 | +78 | 4.9 | 5.7 |
| MEB | 29 | +75 | 5.1 | 7.7 |
| Kültür | 35 | +70 | 4.3 | 6.3 |
| Teksoy | 17 | +66 | 0.8 | 4.6 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Milano | 152 | -285 | 5.7 | 3.8 |
| Kaynakça | 48 | -166 | 10.5 | 7.0 |
| u(y,t)=U∞[cos⁡ωt−e−ω2νycos⁡(ωt−ω2νy | 1 | -122 | 171.9 | 49.8 |
| Torino | 62 | -120 | 6.0 | 4.0 |
| di | 51 | -118 | 3.9 | 1.6 |
| Can | 96 | -109 | 4.4 | 3.3 |
| Garzanti | 13 | -86 | 9.2 | 2.6 |
| in | 35 | -86 | 5.5 | 3.0 |
| 2001 | 32 | -83 | 7.9 | 5.3 |
| arşivlendi | 42 | -77 | 3.5 | 1.7 |
| 左遷至藍關示姪孫湘 | 1 | -72 | 142.2 | 69.9 |
| Il | 61 | -70 | 6.5 | 5.3 |

## wiki_tr_dec

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.074 bpb overall (+8.6% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 16.4 | 7.46 | 7.74 | +3.7 | +8% |
| common (>=20x in set) | 31.7 | 4.31 | 4.79 | +10.0 | +25% |
| first mention | 26.0 | 9.08 | 9.83 | +7.6 | +32% |
| has q/w/x (foreign) | 0.7 | 10.10 | 8.86 | -13.9 | -1% |
| long word (>=12 chars) | 5.9 | 9.14 | 9.86 | +7.3 | +7% |
| mid (2-19x) | 43.7 | 6.74 | 7.52 | +10.4 | +56% |
| number | 6.3 | 8.32 | 8.21 | -1.4 | -1% |
| punct only | 3.1 | 4.03 | 4.58 | +12.0 | +3% |
| rare (1x in set) | 15.3 | 9.91 | 10.61 | +6.6 | +17% |
| repeat mention | 64.7 | 5.36 | 5.98 | +10.5 | +67% |
| sentence start | 6.3 | 9.30 | 10.29 | +9.6 | +10% |
| short word (<=3 chars) | 14.5 | 4.49 | 4.79 | +6.2 | +7% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| getirme | 75 | +175 | 4.5 | 6.8 |
| ve | 850 | +165 | 3.1 | 3.3 |
| ile | 190 | +155 | 4.5 | 5.3 |
| VakıfBank | 111 | +148 | 4.3 | 5.6 |
| ise | 136 | +145 | 2.5 | 3.6 |
| bellek | 77 | +143 | 4.4 | 6.3 |
| bir | 604 | +143 | 2.7 | 2.9 |
| İngilizce | 60 | +130 | 8.8 | 10.9 |
| buyruk | 58 | +116 | 9.2 | 11.2 |
| Bodélé | 23 | +103 | 6.6 | 11.1 |
| Dünya | 41 | +102 | 3.3 | 5.7 |
| sayfa | 72 | +96 | 4.7 | 6.0 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Kaynakça | 44 | -158 | 9.8 | 6.2 |
| uçastok | 4 | -69 | 36.2 | 19.0 |
| 1 | 53 | -68 | 5.7 | 4.4 |
| Riegl | 35 | -61 | 6.3 | 4.5 |
| otnosjaščihsja | 1 | -57 | 66.7 | 9.3 |
| Acosta-Galvis | 4 | -57 | 27.7 | 13.6 |
| Anganoy-Criollo | 2 | -55 | 56.1 | 28.8 |
| Rivero | 16 | -49 | 7.1 | 4.0 |
| nahiyesine | 5 | -45 | 10.7 | 1.6 |
| Falser | 3 | -45 | 22.4 | 7.3 |
| Ardila-Robayo | 2 | -44 | 33.1 | 10.9 |
| mufassal | 5 | -44 | 14.6 | 5.9 |

## wiki_tr_new

Bilge-9B vs the mean of EuroLLM1.5-9B, Gemma2-9B, Llama3-8B, Ministral3-8B, Qwen3.5-9B, TR-Gemma-9B, TR-Llama-8B: +0.073 bpb overall (+7.9% of their bits). Left out (tokens cross word boundaries or carry trailing spaces): Kumru-2B.

| category | words % | ref bits/word | others' mean | ref saves (% of that category's bits) | share of ref's total saving |
|:--|--:|--:|--:|--:|--:|
| capitalized mid-sentence (names) | 14.6 | 9.07 | 9.13 | +0.6 | +1% |
| common (>=20x in set) | 28.8 | 4.64 | 5.06 | +8.3 | +20% |
| first mention | 31.6 | 9.37 | 10.12 | +7.5 | +39% |
| has q/w/x (foreign) | 1.1 | 9.95 | 9.19 | -8.3 | -1% |
| long word (>=12 chars) | 7.6 | 9.25 | 10.44 | +11.4 | +15% |
| mid (2-19x) | 44.8 | 7.32 | 8.08 | +9.3 | +55% |
| number | 4.9 | 10.09 | 9.72 | -3.9 | -3% |
| punct only | 1.5 | 5.46 | 6.09 | +10.3 | +2% |
| rare (1x in set) | 20.0 | 9.92 | 10.75 | +7.7 | +27% |
| repeat mention | 62.1 | 5.88 | 6.50 | +9.6 | +63% |
| sentence start | 5.7 | 9.52 | 10.41 | +8.5 | +8% |
| short word (<=3 chars) | 16.3 | 4.51 | 4.69 | +3.9 | +5% |

Bilge-9B biggest wins (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Bâyiz | 50 | +157 | 6.1 | 9.2 |
| bir | 798 | +153 | 2.9 | 3.1 |
| bellek | 151 | +143 | 4.3 | 5.2 |
| ise | 111 | +123 | 2.9 | 4.0 |
| buyruk | 49 | +119 | 10.2 | 12.6 |
| ile | 189 | +115 | 4.6 | 5.2 |
| ve | 1231 | +102 | 3.1 | 3.2 |
| yonganın | 21 | +98 | 10.4 | 15.1 |
| olarak | 173 | +97 | 1.5 | 2.1 |
| kayan | 21 | +91 | 5.9 | 10.2 |
| veri | 72 | +86 | 5.8 | 7.0 |
| DRAM | 38 | +86 | 6.1 | 8.4 |

Bilge-9B biggest losses (bits summed over all occurrences vs the others' mean):

| word | n | total bits saved | ref bits/occ | others' mean bits/occ |
|:--|--:|--:|--:|--:|
| Khailany | 3 | -72 | 42.7 | 18.6 |
| Rixner | 12 | -59 | 30.3 | 25.4 |
| 1918.1 | 10 | -58 | 18.1 | 12.2 |
| yüzde | 77 | -57 | 4.0 | 3.2 |
| Paşa'nın | 13 | -49 | 6.6 | 2.8 |
| the | 57 | -46 | 2.2 | 1.4 |
| Keckler | 27 | -46 | 12.2 | 10.5 |
| Sankt-Peterburg’daki | 1 | -44 | 56.2 | 11.8 |
| belirtir | 29 | -44 | 7.3 | 5.8 |
| ISCA'da | 10 | -43 | 16.1 | 11.8 |
| buyruğu | 10 | -41 | 18.0 | 13.9 |
| 495469456 | 2 | -41 | 31.6 | 11.1 |
