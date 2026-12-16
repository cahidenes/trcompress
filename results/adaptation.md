# What Turkish training adds: adapted model vs its own base (4-bit NF4, chunk 512)


## TR-Llama-8B vs Llama3-8B

Same tokenizer: yes. Negative = TR-Llama-8B needs fewer bits. Paired 95% CI and sign-flip p over paragraphs.

| dataset | K | Llama3-8B | TR-Llama-8B | change | 95% CI | p |
|:--|--:|--:|--:|--:|:--|--:|
| wiki_tr | 0 | 0.901 | 0.971 | +7.7% | +6.7 to +8.8% | 0.0002 |
| wiki_tr_new | 0 | 0.972 | 1.009 | +3.8% | +3.2 to +4.5% | 0.0002 |
| lit_tr | 0 | 1.317 | 1.478 | +12.3% | +11.8 to +12.8% | 0.0002 |
| talk_tr | 0 | 1.157 | 1.295 | +11.9% | +11.1 to +12.7% | 0.0002 |
| flores_tr | 0 | 0.993 | 0.979 | -1.4% | -1.9 to -0.9% | 0.0002 |
| flores_en | 0 | 0.743 | 0.770 | +3.6% | +3.4 to +3.9% | 0.0002 |
| wiki_en | 0 | 0.706 | 0.740 | +4.8% | +4.4 to +5.2% | 0.0002 |
| wiki_tr | 1536 | 0.772 | 0.837 | +8.4% | +7.3 to +9.4% | 0.0002 |
| wiki_tr_new | 1536 | 0.814 | 0.851 | +4.7% | +4.0 to +5.4% | 0.0002 |
| lit_tr | 1536 | 1.161 | 1.292 | +11.2% | +10.8 to +11.7% | 0.0002 |
| talk_tr | 1536 | 1.005 | 1.118 | +11.3% | +10.4 to +12.1% | 0.0002 |
| flores_tr | 1536 | 0.934 | 0.930 | -0.4% | -0.9 to +0.1% | 0.11 |

- Memorization gap (wiki_tr -> wiki_tr_new, K=0): Llama3-8B +7.9%, TR-Llama-8B +4.0%.
- Saving from 1536 tokens of context, Llama3-8B: flores_tr 6.0%, lit_tr 11.8%, talk_tr 13.2%, wiki_tr 14.3%, wiki_tr_new 16.3%.
- Saving from 1536 tokens of context, TR-Llama-8B: flores_tr 5.0%, lit_tr 12.6%, talk_tr 13.7%, wiki_tr 13.8%, wiki_tr_new 15.6%.

Saving of TR-Llama-8B over Llama3-8B by word category (% of the base's bits in that category; positive = Turkish training helps):

| category                         |   (0, 'flores_en') |   (0, 'flores_tr') |   (0, 'lit_tr') |   (0, 'talk_tr') |   (0, 'wiki_en') |   (0, 'wiki_tr') |   (0, 'wiki_tr_new') |   (1536, 'flores_tr') |   (1536, 'lit_tr') |   (1536, 'talk_tr') |   (1536, 'wiki_tr') |   (1536, 'wiki_tr_new') |
|:---------------------------------|-------------------:|-------------------:|----------------:|-----------------:|-----------------:|-----------------:|---------------------:|----------------------:|-------------------:|--------------------:|--------------------:|------------------------:|
| first mention                    |               -3.9 |                5.7 |           -11.4 |            -10.9 |             -4.3 |             -3.6 |                 -0.6 |                   5.2 |              -10.4 |               -10.2 |                -4.3 |                    -0.8 |
| repeat mention                   |               -3.4 |               -3.5 |           -12.9 |            -12.8 |             -4.3 |            -11.6 |                 -5.2 |                  -5.1 |              -12.1 |               -12.8 |               -13.5 |                    -7.5 |
| capitalized mid-sentence (names) |               -6.4 |                4.7 |           -15.6 |            -12.3 |             -5.7 |             -9.2 |                 -6.8 |                   3.1 |              -13.8 |               -10.8 |                -9.9 |                    -7.6 |
| long word (>=12 chars)           |               -4.7 |                6.9 |           -10.2 |             -9.1 |             -3.7 |             -3.2 |                 -0.6 |                   6.1 |              -10   |                -8.9 |                -4.9 |                    -2.8 |
| short word (<=3 chars)           |               -3.3 |                4.5 |            -8.7 |             -7.8 |             -4.1 |             -5.1 |                 -2.5 |                   3.1 |               -7.8 |                -6.7 |                -5.2 |                    -3.2 |
| rare (1x in set)                 |               -4.3 |                6.5 |           -11.7 |            -10.1 |             -3.9 |             -2.9 |                  0.1 |                   6.1 |              -10.5 |                -9.5 |                -3.5 |                    -0.2 |
| common (>=20x in set)            |               -2.7 |               -6.7 |           -12.9 |            -12.5 |             -3.9 |            -15.6 |                 -5.8 |                  -9.2 |              -12.1 |               -11.8 |               -16.6 |                    -7.7 |
| number                           |               -6.2 |               -1   |           -15.8 |            -13.1 |             -5.9 |             -5.5 |                 -5.2 |                  -1.1 |              -12.4 |                -8.5 |                -6.4 |                    -5.3 |
| punct only                       |               -2.3 |              -22.1 |           -19.6 |            -16.3 |            -25   |            -48   |                -62.3 |                 -19   |              -11.2 |               -13.7 |               -38.9 |                   -76.5 |
| has q/w/x (foreign)              |               -3.4 |                3.6 |           -20.3 |            -11.1 |             -3.7 |             -3.3 |                 -0.7 |                   5.4 |              -14.2 |               -11   |                -2.1 |                     0.3 |

## TR-Gemma-9B vs Gemma2-9B

Same tokenizer: yes. Negative = TR-Gemma-9B needs fewer bits. Paired 95% CI and sign-flip p over paragraphs.

| dataset | K | Gemma2-9B | TR-Gemma-9B | change | 95% CI | p |
|:--|--:|--:|--:|--:|:--|--:|
| wiki_tr | 0 | 0.881 | 0.862 | -2.1% | -2.6 to -1.5% | 0.0002 |
| wiki_tr_new | 0 | 0.929 | 0.902 | -2.9% | -3.2 to -2.5% | 0.0002 |
| lit_tr | 0 | 1.262 | 1.188 | -5.9% | -6.2 to -5.5% | 0.0002 |
| talk_tr | 0 | 1.104 | 1.064 | -3.6% | -4.2 to -3.1% | 0.0002 |
| flores_tr | 0 | 0.926 | 0.916 | -1.2% | -1.5 to -0.8% | 0.0002 |
| flores_en | 0 | 0.768 | 0.774 | +0.9% | +0.5 to +1.2% | 0.0002 |
| wiki_en | 0 | 0.732 | 0.749 | +2.3% | +2.0 to +2.6% | 0.0002 |
| wiki_tr | 1536 | 0.746 | 0.732 | -1.9% | -2.3 to -1.4% | 0.0002 |
| wiki_tr_new | 1536 | 0.762 | 0.741 | -2.7% | -3.0 to -2.4% | 0.0002 |
| lit_tr | 1536 | 1.103 | 1.036 | -6.0% | -6.5 to -5.6% | 0.0002 |
| talk_tr | 1536 | 0.955 | 0.921 | -3.5% | -4.1 to -3.0% | 0.0002 |
| flores_tr | 1536 | 0.863 | 0.845 | -2.2% | -2.5 to -1.8% | 0.0002 |

- Memorization gap (wiki_tr -> wiki_tr_new, K=0): Gemma2-9B +5.5%, TR-Gemma-9B +4.7%.
- Saving from 1536 tokens of context, Gemma2-9B: flores_tr 6.8%, lit_tr 12.6%, talk_tr 13.5%, wiki_tr 15.3%, wiki_tr_new 18.0%.
- Saving from 1536 tokens of context, TR-Gemma-9B: flores_tr 7.7%, lit_tr 12.8%, talk_tr 13.4%, wiki_tr 15.1%, wiki_tr_new 17.9%.

Saving of TR-Gemma-9B over Gemma2-9B by word category (% of the base's bits in that category; positive = Turkish training helps):

| category                         |   (0, 'flores_en') |   (0, 'flores_tr') |   (0, 'lit_tr') |   (0, 'talk_tr') |   (0, 'wiki_en') |   (0, 'wiki_tr') |   (0, 'wiki_tr_new') |   (1536, 'flores_tr') |   (1536, 'lit_tr') |   (1536, 'talk_tr') |   (1536, 'wiki_tr') |   (1536, 'wiki_tr_new') |
|:---------------------------------|-------------------:|-------------------:|----------------:|-----------------:|-----------------:|-----------------:|---------------------:|----------------------:|-------------------:|--------------------:|--------------------:|------------------------:|
| first mention                    |                4.8 |                3.8 |             7.6 |              5   |              0.4 |              3.7 |                  4.3 |                   4.6 |                8.1 |                 5.8 |                 4.2 |                     4.8 |
| repeat mention                   |               -3.5 |               -1.6 |             4.4 |              2.4 |             -4.2 |              0.8 |                  1.7 |                  -0.5 |                4.1 |                 1.2 |                -0.2 |                     1.4 |
| capitalized mid-sentence (names) |                3.5 |                6.4 |             7.5 |              7.6 |             -1.2 |              4.4 |                  3.6 |                   6   |                6.1 |                 6.3 |                 3.8 |                     2.6 |
| long word (>=12 chars)           |                5.4 |                1.9 |             5.5 |              5.8 |              1.9 |              1.5 |                  4.8 |                   2.7 |                6.4 |                 5.9 |                 2.7 |                     4.8 |
| short word (<=3 chars)           |               -7.8 |               -4.9 |            -1.1 |             -2   |             -9.1 |             -2.1 |                 -3.6 |                  -3.9 |               -0.6 |                -1.9 |                -2.3 |                    -2.8 |
| rare (1x in set)                 |                5.2 |                4.1 |             7.7 |              4.9 |              0.7 |              3.4 |                  4.2 |                   4.7 |                8.2 |                 5.7 |                 3.7 |                     4.8 |
| common (>=20x in set)            |               -6.7 |               -7   |             1.6 |             -1.2 |             -6.5 |             -1.3 |                 -2.5 |                  -5   |                1.1 |                -2   |                -2   |                    -1.6 |
| number                           |               -6.3 |               -4.6 |             1.3 |              1.3 |             -4.8 |             -3.1 |                 -1.5 |                  -3.2 |               -0.5 |                -0.1 |                -2.4 |                    -0.8 |
| punct only                       |               -2.8 |               -8   |             0.7 |              7.2 |             15.3 |              9.2 |                 21.9 |                  -5.3 |                1.1 |                 4.4 |                -8.7 |                    -8   |
| has q/w/x (foreign)              |               -0.4 |                8.7 |             2.2 |              1.2 |             -2.8 |              1.4 |                  3.1 |                   8.9 |                7   |                 1.1 |                 0.1 |                     2.3 |
