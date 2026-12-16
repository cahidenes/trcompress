# Result tables

### Layer 1 - tokenizers on FLORES (Turkish unless noted)

| tokenizer       | also used by                                   | group        |   vocab |   % vocab w/ TR chars |   TR tok/1k words |   EN tok/1k words |   TR/EN |   fertility |   % words split |   bytes/token | lossless   |
|:----------------|:-----------------------------------------------|:-------------|--------:|----------------------:|------------------:|------------------:|--------:|------------:|----------------:|--------------:|:-----------|
| Bilge-9B        |                                                | turkish      |  144000 |                 22.50 |           1359.00 |           1199.00 |    0.92 |        1.20 |           16.70 |          6.01 | True       |
| BERTurk         |                                                | turkish      |   32000 |                 39.60 |           1508.00 |           2113.00 |    0.58 |        1.33 |           25.40 |          5.41 | False      |
| TR-GPT2-124M    | TR-GPT2-355M, TR-GPT2-774M                     | turkish      |   50257 |                 42.10 |           1512.00 |           1948.00 |    0.63 |        1.29 |           22.50 |          5.40 | True       |
| Kumru-2B        |                                                | turkish      |   50176 |                 45.00 |           1520.00 |           1940.00 |    0.64 |        1.47 |           35.80 |          5.37 | True       |
| XLM-R           |                                                | multilingual |  250002 |                  2.40 |           1744.00 |           1368.00 |    1.04 |        1.58 |           42.20 |          4.68 | False      |
| XGLM-564M       |                                                | multilingual |  256008 |                  2.30 |           1759.00 |           1283.00 |    1.12 |        1.58 |           44.60 |          4.64 | False      |
| Trendyol-7B     |                                                | turkish      |   44222 |                 13.60 |           2006.00 |           1410.00 |    1.16 |        1.78 |           42.80 |          4.07 | True       |
| mT5             |                                                | multilingual |  250100 |                  1.60 |           2067.00 |           1507.00 |    1.12 |        1.90 |           67.40 |          3.95 | False      |
| SmolLM3-3B      |                                                | english      |  128256 |                  1.40 |           2085.00 |           1215.00 |    1.40 |        1.92 |           52.90 |          3.91 | True       |
| TR-Llama-8B     |                                                | turkish      |  128256 |                  1.40 |           2085.00 |           1215.00 |    1.40 |        1.92 |           52.90 |          3.91 | True       |
| Llama3.2-1B     | Llama3.2-3B, Llama3.1-8B                       | multilingual |  128256 |                  1.40 |           2085.00 |           1215.00 |    1.40 |        1.92 |           52.90 |          3.91 | True       |
| Gemma3-270M     | Gemma3-1B, Gemma3-4B                           | multilingual |  262145 |                  0.90 |           2089.00 |           1261.00 |    1.35 |        1.84 |           54.10 |          3.91 | True       |
| Gemma4-E4B      |                                                | multilingual |  262144 |                  0.90 |           2089.00 |           1261.00 |    1.35 |        1.84 |           54.10 |          3.91 | True       |
| Gemma4-E2B      |                                                | multilingual |  262144 |                  0.90 |           2089.00 |           1261.00 |    1.35 |        1.84 |           54.10 |          3.91 | True       |
| GPT-4o (o200k)  |                                                | multilingual |  200019 |                  1.10 |           2103.00 |           1202.00 |    1.43 |        1.94 |           58.40 |          3.88 | True       |
| TR-Gemma-9B     | Gemma2-2B                                      | turkish      |  256000 |                  1.10 |           2134.00 |           1258.00 |    1.38 |        1.89 |           55.90 |          3.82 | True       |
| Qwen3.5-0.8B    | Qwen3.5-2B, Qwen3.5-4B, Qwen3.5-9B             | multilingual |  248077 |                  1.00 |           2210.00 |           1277.00 |    1.41 |        1.99 |           58.80 |          3.69 | True       |
| Ministral3-3B   | Ministral3-8B                                  | multilingual |  131072 |                  1.30 |           2271.00 |           1245.00 |    1.49 |        2.11 |           63.00 |          3.59 | True       |
| LFM3-1.7B       |                                                | multilingual |  125033 |                  1.40 |           2284.00 |           1233.00 |    1.51 |        2.12 |           61.40 |          3.57 | True       |
| LFM2.5-2.6B     |                                                | multilingual |  125017 |                  1.40 |           2284.00 |           1233.00 |    1.51 |        2.12 |           61.40 |          3.57 | True       |
| mGPT-1.3B       |                                                | multilingual |  100000 |                  2.00 |           2315.00 |           1327.00 |    1.42 |        2.09 |           62.80 |          3.53 | True       |
| Qwen2.5-0.5B    | Qwen2.5-1.5B, Qwen2.5-3B, Qwen2.5-7B           | multilingual |  151665 |                  1.00 |           2454.00 |           1236.00 |    1.62 |        2.29 |           67.20 |          3.33 | True       |
| Qwen3-0.6B      | Qwen3-1.7B, Qwen3-4B, Qwen3-8B, Trendyol-8B-T1 | multilingual |  151669 |                  1.00 |           2454.00 |           1236.00 |    1.62 |        2.29 |           67.20 |          3.33 | True       |
| Granite4.0-350M | Granite4.0-1B, Granite4.1-3B, Granite4.1-8B    | multilingual |  100352 |                  0.30 |           2857.00 |           1215.00 |    1.92 |        2.69 |           76.80 |          2.86 | True       |
| GPT-4 (cl100k)  |                                                | english      |  100277 |                  0.30 |           2857.00 |           1215.00 |    1.92 |        2.69 |           76.80 |          2.86 | True       |
| Olmo3-7B        |                                                | english      |  100278 |                  0.30 |           2857.00 |           1215.00 |    1.92 |        2.69 |           76.80 |          2.86 | True       |
| LFM2.5-230M     |                                                | multilingual |   64402 |                  0.80 |           3404.00 |           1239.00 |    2.24 |        3.23 |           83.00 |          2.40 | True       |
| LFM2.5-350M     | LFM2.5-1.2B                                    | multilingual |   64400 |                  0.80 |           3404.00 |           1239.00 |    2.24 |        3.23 |           83.00 |          2.40 | True       |
| GPT2-124M       |                                                | english      |   50257 |                  0.10 |           3665.00 |           1256.00 |    2.38 |        3.43 |           82.70 |          2.23 | True       |
| SmolLM2-135M    | SmolLM2-360M                                   | english      |   49152 |                  0.10 |           3702.00 |           1288.00 |    2.34 |        3.45 |           84.30 |          2.20 | True       |

### Layer 2 - model statistics (chunk 512)

| model           | group        |   params_m | dtype    | dataset   |   bits_per_byte |   bits_per_char |   bits_per_token |   perplexity |   top1_pct |   top10_pct |   initial_bits_per_tok |   cont_bits_per_tok |   cont_bits_pct | lossless_tokenizer   |   tokens_per_sec |
|:----------------|:-------------|-----------:|:---------|:----------|----------------:|----------------:|-----------------:|-------------:|-----------:|------------:|-----------------------:|--------------------:|----------------:|:---------------------|-----------------:|
| Bilge-9B        | turkish      |       9032 | nf4      | flores_tr |            0.84 |            0.92 |             5.05 |        33.22 |      42.53 |       71.46 |                   6.11 |                2.42 |            7.05 | True                 |          4012.17 |
| EuroLLM1.5-9B   | multilingual |       9152 | nf4      | flores_tr |            0.87 |            0.95 |             3.36 |        10.23 |      54.09 |       81.69 |                   5.24 |                1.62 |           19.87 | True                 |          4142.77 |
| Kumru-2B        | turkish      |       2375 | nf4      | flores_tr |            0.90 |            0.98 |             4.83 |        28.46 |      37.02 |       68.03 |                   6.61 |                2.78 |           17.93 | True                 |         15324.14 |
| TR-Gemma-9B     | turkish      |       9242 | nf4      | flores_tr |            0.92 |            1.00 |             3.50 |        11.32 |      52.52 |       80.97 |                   5.62 |                1.60 |           18.96 | True                 |          3088.30 |
| Gemma2-9B       | multilingual |       9242 | nf4      | flores_tr |            0.93 |            1.01 |             3.54 |        11.65 |      51.66 |       80.11 |                   5.71 |                1.63 |           19.12 | True                 |          2970.68 |
| Ministral3-8B   | multilingual |       8918 | nf4      | flores_tr |            0.94 |            1.02 |             3.37 |        10.33 |      51.41 |       80.75 |                   5.54 |                1.58 |           22.83 | True                 |          4427.81 |
| Qwen3.5-9B      | multilingual |       9653 | nf4      | flores_tr |            0.94 |            1.02 |             3.47 |        11.11 |      51.24 |       79.71 |                   5.70 |                1.66 |           21.35 | True                 |          3217.92 |
| TR-GPT2-774M    | turkish      |        774 | bfloat16 | flores_tr |            0.96 |            1.04 |             5.18 |        36.22 |      37.09 |       64.84 |                   6.70 |                2.76 |           10.07 | True                 |         30961.11 |
| TR-Llama-8B     | turkish      |       8030 | nf4      | flores_tr |            0.98 |            1.07 |             3.83 |        14.23 |      48.69 |       77.68 |                   6.14 |                1.66 |           19.17 | True                 |          4611.54 |
| Gemma4-E2B      | multilingual |       5123 | nf4      | flores_tr |            0.98 |            1.07 |             3.83 |        14.17 |      48.21 |       77.29 |                   6.01 |                1.84 |           19.37 | True                 |          9658.95 |
| TR-GPT2-355M    | turkish      |        355 | bfloat16 | flores_tr |            0.98 |            1.07 |             5.29 |        39.15 |      36.49 |       63.98 |                   6.82 |                2.88 |           10.30 | True                 |         60794.89 |
| Llama3-8B       | multilingual |       8030 | nf4      | flores_tr |            0.99 |            1.08 |             3.88 |        14.77 |      46.65 |       76.60 |                   6.09 |                1.83 |           20.83 | True                 |          4322.82 |
| Qwen3.5-4B      | multilingual |       4660 | nf4      | flores_tr |            1.01 |            1.10 |             3.75 |        13.41 |      48.75 |       77.54 |                   6.07 |                1.86 |           22.24 | True                 |          4633.24 |
| Ministral3-3B   | multilingual |       3849 | nf4      | flores_tr |            1.02 |            1.11 |             3.67 |        12.76 |      48.17 |       78.19 |                   5.96 |                1.81 |           24.07 | True                 |          9202.02 |
| Gemma3-1B       | multilingual |       1000 | bfloat16 | flores_tr |            1.03 |            1.12 |             4.02 |        16.20 |      46.53 |       75.53 |                   6.32 |                1.95 |           19.61 | True                 |         18183.20 |
| TR-GPT2-124M    | turkish      |        124 | nf4      | flores_tr |            1.08 |            1.18 |             5.84 |        57.32 |      31.87 |       60.11 |                   7.35 |                3.39 |           10.99 | True                 |        113478.30 |
| Qwen3.5-2B      | multilingual |       2274 | nf4      | flores_tr |            1.13 |            1.23 |             4.17 |        18.02 |      44.64 |       74.03 |                   6.66 |                2.22 |           23.78 | True                 |          9808.97 |
| Llama3.2-1B     | multilingual |       1236 | bfloat16 | flores_tr |            1.13 |            1.24 |             4.44 |        21.72 |      42.02 |       71.79 |                   6.86 |                2.21 |           22.05 | True                 |         21547.30 |
| Granite4.1-8B   | multilingual |       8381 | nf4      | flores_tr |            1.13 |            1.24 |             3.24 |         9.45 |      53.05 |       81.09 |                   5.99 |                1.70 |           31.06 | True                 |          4297.27 |
| XGLM-564M       | multilingual |        564 | bfloat16 | flores_tr |            1.17 |            1.27 |             5.43 |        43.22 |      35.05 |       64.05 |                   7.45 |                2.89 |           17.56 | False                |         23912.30 |
| Gemma3-270M     | multilingual |        268 | bfloat16 | flores_tr |            1.25 |            1.36 |             4.86 |        29.10 |      38.85 |       68.57 |                   7.40 |                2.70 |           22.45 | True                 |         31203.92 |
| Granite4.1-3B   | multilingual |       3403 | nf4      | flores_tr |            1.28 |            1.40 |             3.66 |        12.68 |      48.55 |       78.02 |                   6.55 |                2.06 |           33.21 | True                 |          9301.21 |
| LFM2.5-2.6B     | multilingual |       2697 | nf4      | flores_tr |            1.30 |            1.41 |             4.64 |        24.91 |      40.24 |       71.05 |                   7.17 |                2.69 |           28.42 | True                 |         11670.97 |
| LFM3-1.7B       | multilingual |       1729 | nf4      | flores_tr |            1.30 |            1.42 |             4.65 |        25.15 |      39.81 |       70.46 |                   7.24 |                2.68 |           28.21 | True                 |         15400.72 |
| Qwen3.5-0.8B    | multilingual |        873 | nf4      | flores_tr |            1.31 |            1.42 |             4.83 |        28.43 |      38.67 |       68.51 |                   7.39 |                2.91 |           26.96 | True                 |         14202.97 |
| Olmo3-7B        | english      |       7298 | nf4      | flores_tr |            1.36 |            1.48 |             3.88 |        14.72 |      45.62 |       75.79 |                   6.88 |                2.21 |           33.71 | True                 |          4601.37 |
| Qwen3-0.6B      | multilingual |        596 | bfloat16 | flores_tr |            1.36 |            1.48 |             4.52 |        22.94 |      41.17 |       70.91 |                   7.38 |                2.53 |           29.34 | True                 |         28909.13 |
| Granite4.0-1B   | multilingual |       1632 | nf4      | flores_tr |            1.51 |            1.64 |             4.31 |        19.78 |      41.64 |       72.54 |                   7.35 |                2.65 |           36.36 | True                 |         16515.88 |
| SmolLM3-3B      | english      |       3075 | nf4      | flores_tr |            1.52 |            1.65 |             5.93 |        61.11 |      33.66 |       62.78 |                   8.74 |                3.49 |           25.99 | True                 |         10522.10 |
| Qwen2.5-0.5B    | multilingual |        494 | bfloat16 | flores_tr |            1.57 |            1.70 |             5.21 |        36.96 |      35.75 |       65.88 |                   8.24 |                3.14 |           31.66 | True                 |         37227.13 |
| SmolLM2-360M    | english      |        362 | bfloat16 | flores_tr |            1.92 |            2.09 |             4.22 |        18.68 |      41.76 |       73.82 |                   7.30 |                2.97 |           45.38 | True                 |         62233.23 |
| Granite4.0-350M | multilingual |        352 | nf4      | flores_tr |            2.03 |            2.21 |             5.79 |        55.25 |      27.32 |       59.77 |                   8.65 |                4.31 |           44.01 | True                 |         50254.37 |
| LFM2.5-1.2B     | multilingual |       1170 | nf4      | flores_tr |            2.09 |            2.27 |             5.00 |        32.06 |      36.02 |       67.10 |                   8.24 |                3.57 |           46.49 | True                 |         26185.64 |
| SmolLM2-135M    | english      |        135 | bfloat16 | flores_tr |            2.24 |            2.44 |             4.94 |        30.78 |      36.55 |       67.58 |                   7.93 |                3.75 |           48.97 | True                 |        106055.49 |
| LFM2.5-350M     | multilingual |        354 | nf4      | flores_tr |            2.50 |            2.72 |             5.99 |        63.39 |      27.60 |       57.86 |                   8.93 |                4.73 |           51.47 | True                 |         63862.86 |
| LFM2.5-230M     | multilingual |        230 | nf4      | flores_tr |            2.62 |            2.86 |             6.29 |        78.24 |      27.26 |       55.14 |                   9.35 |                4.92 |           50.99 | True                 |         83422.14 |
| GPT2-124M       | english      |        124 | nf4      | flores_tr |            3.26 |            3.54 |             7.25 |       151.92 |      23.28 |       48.81 |                   9.43 |                6.52 |           58.06 | True                 |        115243.42 |
| EuroLLM1.5-9B   | multilingual |       9152 | nf4      | wiki_tr   |            0.78 |            0.84 |             2.50 |         5.64 |      65.21 |       87.68 |                   4.16 |                1.34 |           21.42 | True                 |          4156.97 |
| TR-Gemma-9B     | turkish      |       9242 | nf4      | wiki_tr   |            0.86 |            0.93 |             2.79 |         6.91 |      61.29 |       85.95 |                   4.70 |                1.47 |           21.18 | True                 |          3098.98 |
| Bilge-9B        | turkish      |       9032 | nf4      | wiki_tr   |            0.86 |            0.93 |             3.94 |        15.39 |      54.96 |       79.72 |                   5.38 |                2.44 |           12.56 | True                 |          4071.33 |
| Ministral3-8B   | multilingual |       8918 | nf4      | wiki_tr   |            0.87 |            0.94 |             2.73 |         6.64 |      60.34 |       85.34 |                   4.61 |                1.47 |           24.27 | True                 |          4464.45 |
| Gemma2-9B       | multilingual |       9242 | nf4      | wiki_tr   |            0.88 |            0.95 |             2.85 |         7.20 |      60.67 |       85.37 |                   4.80 |                1.53 |           21.55 | True                 |          2982.67 |
| Qwen3.5-9B      | multilingual |       9653 | nf4      | wiki_tr   |            0.89 |            0.96 |             2.76 |         6.77 |      60.55 |       85.06 |                   4.78 |                1.52 |           23.99 | True                 |          3221.83 |
| Llama3-8B       | multilingual |       8030 | nf4      | wiki_tr   |            0.90 |            0.97 |             3.06 |         8.35 |      57.10 |       82.77 |                   5.00 |                1.64 |           21.80 | True                 |          4386.19 |
| Kumru-2B        | turkish      |       2375 | nf4      | wiki_tr   |            0.93 |            1.01 |             3.47 |        11.07 |      52.03 |       79.50 |                   5.31 |                2.30 |           24.11 | True                 |         15401.37 |
| Gemma4-E2B      | multilingual |       5123 | nf4      | wiki_tr   |            0.96 |            1.03 |             3.13 |         8.73 |      56.95 |       82.57 |                   5.19 |                1.76 |           22.21 | True                 |          9657.68 |
| Ministral3-3B   | multilingual |       3849 | nf4      | wiki_tr   |            0.97 |            1.05 |             3.05 |         8.28 |      56.82 |       82.75 |                   5.07 |                1.74 |           25.65 | True                 |          9219.85 |
| TR-Llama-8B     | turkish      |       8030 | nf4      | wiki_tr   |            0.97 |            1.05 |             3.30 |         9.83 |      55.40 |       81.47 |                   5.37 |                1.75 |           21.69 | True                 |          4619.40 |
| Qwen3.5-4B      | multilingual |       4660 | nf4      | wiki_tr   |            0.97 |            1.05 |             3.02 |         8.13 |      57.91 |       83.03 |                   5.15 |                1.74 |           25.12 | True                 |          4631.83 |
| TR-GPT2-774M    | turkish      |        774 | bfloat16 | wiki_tr   |            1.01 |            1.09 |             4.25 |        19.02 |      46.57 |       71.99 |                   6.02 |                2.86 |           15.97 | True                 |         30813.12 |
| Gemma3-1B       | multilingual |       1000 | bfloat16 | wiki_tr   |            1.03 |            1.11 |             3.37 |        10.34 |      54.71 |       80.70 |                   5.55 |                1.93 |           22.62 | True                 |         18186.85 |
| Granite4.1-8B   | multilingual |       8381 | nf4      | wiki_tr   |            1.05 |            1.14 |             2.85 |         7.23 |      59.25 |       83.91 |                   5.19 |                1.62 |           29.77 | True                 |          4305.81 |
| TR-GPT2-355M    | turkish      |        355 | bfloat16 | wiki_tr   |            1.06 |            1.15 |             4.46 |        21.96 |      45.19 |       70.29 |                   6.25 |                3.14 |           16.75 | True                 |         60672.80 |
| Llama3.2-1B     | multilingual |       1236 | bfloat16 | wiki_tr   |            1.09 |            1.18 |             3.70 |        12.98 |      51.10 |       77.46 |                   5.92 |                2.15 |           23.75 | True                 |         22231.97 |
| Qwen3.5-2B      | multilingual |       2274 | nf4      | wiki_tr   |            1.11 |            1.20 |             3.45 |        10.95 |      53.61 |       79.75 |                   5.79 |                2.11 |           26.65 | True                 |          9812.76 |
| LFM3-1.7B       | multilingual |       1729 | nf4      | wiki_tr   |            1.20 |            1.30 |             3.81 |        13.99 |      50.04 |       77.10 |                   6.12 |                2.40 |           28.18 | True                 |         15419.17 |
| LFM2.5-2.6B     | multilingual |       2697 | nf4      | wiki_tr   |            1.20 |            1.30 |             3.81 |        14.02 |      49.62 |       77.43 |                   6.10 |                2.45 |           28.65 | True                 |         11698.01 |
| Granite4.1-3B   | multilingual |       3403 | nf4      | wiki_tr   |            1.21 |            1.30 |             3.27 |         9.63 |      54.71 |       80.78 |                   5.80 |                1.97 |           31.72 | True                 |          9308.22 |
| XGLM-564M       | multilingual |        564 | bfloat16 | wiki_tr   |            1.22 |            1.32 |             4.98 |        31.48 |      42.53 |       67.43 |                   7.10 |                3.10 |           19.71 | False                |         23995.93 |
| TR-GPT2-124M    | turkish      |        124 | nf4      | wiki_tr   |            1.26 |            1.36 |             5.30 |        39.32 |      39.23 |       65.67 |                   7.13 |                3.89 |           17.46 | True                 |        114418.91 |
| Gemma3-270M     | multilingual |        268 | bfloat16 | wiki_tr   |            1.28 |            1.38 |             4.19 |        18.29 |      47.34 |       74.32 |                   6.66 |                2.71 |           25.56 | True                 |         31275.06 |
| Olmo3-7B        | english      |       7298 | nf4      | wiki_tr   |            1.29 |            1.39 |             3.49 |        11.26 |      51.64 |       78.80 |                   6.13 |                2.15 |           32.23 | True                 |          4596.50 |
| Qwen3.5-0.8B    | multilingual |        873 | nf4      | wiki_tr   |            1.30 |            1.40 |             4.04 |        16.49 |      47.98 |       75.10 |                   6.53 |                2.74 |           29.58 | True                 |         13359.71 |
| Qwen3-0.6B      | multilingual |        596 | bfloat16 | wiki_tr   |            1.35 |            1.45 |             3.91 |        15.07 |      49.49 |       75.87 |                   6.53 |                2.51 |           31.46 | True                 |         28856.88 |
| SmolLM3-3B      | english      |       3075 | nf4      | wiki_tr   |            1.37 |            1.48 |             4.65 |        25.02 |      45.54 |       71.89 |                   7.24 |                3.06 |           26.85 | True                 |         10513.05 |
| Granite4.0-1B   | multilingual |       1632 | nf4      | wiki_tr   |            1.44 |            1.55 |             3.90 |        14.89 |      48.19 |       75.66 |                   6.61 |                2.58 |           34.80 | True                 |         16544.20 |
| Qwen2.5-0.5B    | multilingual |        494 | bfloat16 | wiki_tr   |            1.53 |            1.65 |             4.45 |        21.84 |      45.23 |       71.80 |                   7.25 |                3.02 |           33.32 | True                 |         37253.27 |
| SmolLM2-360M    | english      |        362 | bfloat16 | wiki_tr   |            1.79 |            1.93 |             3.82 |        14.14 |      48.99 |       76.54 |                   6.56 |                2.78 |           42.11 | True                 |         62247.06 |
| LFM2.5-1.2B     | multilingual |       1170 | nf4      | wiki_tr   |            1.89 |            2.04 |             4.51 |        22.82 |      43.53 |       70.96 |                   7.44 |                3.29 |           41.34 | True                 |         26212.30 |
| Granite4.0-350M | multilingual |        352 | nf4      | wiki_tr   |            1.90 |            2.05 |             5.16 |        35.67 |      36.95 |       65.12 |                   7.91 |                4.02 |           40.86 | True                 |         50438.69 |
| SmolLM2-135M    | english      |        135 | bfloat16 | wiki_tr   |            2.07 |            2.23 |             4.42 |        21.47 |      44.52 |       71.46 |                   7.18 |                3.44 |           44.94 | True                 |        108237.29 |
| LFM2.5-350M     | multilingual |        354 | nf4      | wiki_tr   |            2.27 |            2.45 |             5.42 |        42.74 |      36.10 |       62.93 |                   8.23 |                4.37 |           45.81 | True                 |         63890.51 |
| LFM2.5-230M     | multilingual |        230 | nf4      | wiki_tr   |            2.38 |            2.57 |             5.67 |        50.84 |      35.45 |       60.64 |                   8.57 |                4.55 |           45.52 | True                 |         83307.43 |
| GPT2-124M       | english      |        124 | nf4      | wiki_tr   |            2.86 |            3.09 |             6.39 |        83.62 |      34.20 |       56.59 |                   8.95 |                5.78 |           50.58 | True                 |        115244.68 |

### Contamination check - old vs. newly created Turkish Wikipedia articles (bits/byte)

| model           | group        | dtype    |   wiki_tr |   wiki_tr_new |   gap_pct |
|:----------------|:-------------|:---------|----------:|--------------:|----------:|
| EuroLLM1.5-9B   | multilingual | nf4      |     0.780 |         0.855 |     9.542 |
| TR-Gemma-9B     | turkish      | nf4      |     0.862 |         0.902 |     4.658 |
| Bilge-9B        | turkish      | nf4      |     0.863 |         0.854 |    -1.033 |
| Ministral3-8B   | multilingual | nf4      |     0.868 |         0.910 |     4.925 |
| Gemma2-9B       | multilingual | nf4      |     0.881 |         0.929 |     5.482 |
| Qwen3.5-9B      | multilingual | nf4      |     0.887 |         0.911 |     2.759 |
| Llama3-8B       | multilingual | nf4      |     0.901 |         0.972 |     7.890 |
| Kumru-2B        | turkish      | nf4      |     0.935 |         0.974 |     4.208 |
| Gemma4-E2B      | multilingual | nf4      |     0.956 |         1.012 |     5.881 |
| Ministral3-3B   | multilingual | nf4      |     0.969 |         1.013 |     4.506 |
| TR-Llama-8B     | turkish      | nf4      |     0.971 |         1.009 |     3.979 |
| Qwen3.5-4B      | multilingual | nf4      |     0.972 |         1.002 |     3.147 |
| TR-GPT2-774M    | turkish      | bfloat16 |     1.012 |         1.047 |     3.391 |
| Gemma3-1B       | multilingual | bfloat16 |     1.031 |         1.089 |     5.622 |
| Granite4.1-8B   | multilingual | nf4      |     1.053 |         1.098 |     4.297 |
| TR-GPT2-355M    | turkish      | bfloat16 |     1.062 |         1.072 |     0.910 |
| Llama3.2-1B     | multilingual | bfloat16 |     1.088 |         1.155 |     6.144 |
| Qwen3.5-2B      | multilingual | nf4      |     1.110 |         1.145 |     3.165 |
| LFM3-1.7B       | multilingual | nf4      |     1.203 |         1.279 |     6.291 |
| LFM2.5-2.6B     | multilingual | nf4      |     1.204 |         1.266 |     5.153 |
| Granite4.1-3B   | multilingual | nf4      |     1.205 |         1.238 |     2.722 |
| XGLM-564M       | multilingual | bfloat16 |     1.219 |         1.262 |     3.515 |
| TR-GPT2-124M    | turkish      | nf4      |     1.262 |         1.230 |    -2.551 |
| Gemma3-270M     | multilingual | bfloat16 |     1.282 |         1.326 |     3.383 |
| Olmo3-7B        | english      | nf4      |     1.289 |         1.326 |     2.864 |
| Qwen3.5-0.8B    | multilingual | nf4      |     1.299 |         1.325 |     1.934 |
| Qwen3-0.6B      | multilingual | bfloat16 |     1.345 |         1.343 |    -0.130 |
| SmolLM3-3B      | english      | nf4      |     1.367 |         1.457 |     6.583 |
| Granite4.0-1B   | multilingual | nf4      |     1.437 |         1.452 |     1.046 |
| Qwen2.5-0.5B    | multilingual | bfloat16 |     1.529 |         1.547 |     1.196 |
| SmolLM2-360M    | english      | bfloat16 |     1.788 |         1.849 |     3.403 |
| LFM2.5-1.2B     | multilingual | nf4      |     1.891 |         2.026 |     7.092 |
| Granite4.0-350M | multilingual | nf4      |     1.902 |         1.915 |     0.665 |
| SmolLM2-135M    | english      | bfloat16 |     2.070 |         2.144 |     3.605 |
| LFM2.5-350M     | multilingual | nf4      |     2.271 |         2.394 |     5.421 |
| LFM2.5-230M     | multilingual | nf4      |     2.376 |         2.516 |     5.890 |
| GPT2-124M       | english      | nf4      |     2.862 |         3.093 |     8.090 |

### Layer 3 - real codec on flores_tr (first 64 KB) vs. classic compressors

| label                       | group        |   bpb |   compress KB/s |   decompress KB/s |
|:----------------------------|:-------------|------:|----------------:|------------------:|
| Bilge-9B [ac]               | turkish      | 0.868 |           1.392 |             1.392 |
| EuroLLM1.5-9B [ac]          | multilingual | 0.900 |           2.057 |             2.057 |
| TR-Gemma-9B [ac]            | turkish      | 0.930 |           0.586 |             0.588 |
| Kumru-2B [ac]               | turkish      | 0.932 |           7.752 |             7.765 |
| Gemma2-9B [ac]              | multilingual | 0.952 |           0.571 |             0.570 |
| Ministral3-8B [ac]          | multilingual | 0.965 |           2.189 |             2.191 |
| Qwen3.5-9B [ac]             | multilingual | 0.979 |           0.737 |             0.737 |
| TR-GPT2-774M [ac]           | turkish      | 0.999 |           7.833 |             7.915 |
| TR-Llama-8B [ac]            | turkish      | 1.001 |           2.617 |             2.616 |
| Gemma4-E2B [ac]             | multilingual | 1.011 |           1.838 |             1.837 |
| TR-GPT2-355M [ac]           | turkish      | 1.024 |          12.610 |            12.788 |
| Llama3-8B [ac]              | multilingual | 1.024 |           0.913 |             0.954 |
| Gemma3-1B [ac]              | multilingual | 1.060 |           2.782 |             2.794 |
| Ministral3-3B [ac]          | multilingual | 1.060 |           2.672 |             2.672 |
| Qwen3.5-4B [ac]             | multilingual | 1.060 |           1.305 |             1.140 |
| TR-GPT2-124M [ac]           | turkish      | 1.122 |          22.010 |            22.207 |
| Bilge-9B [rank-xz]          | turkish      | 1.133 |           1.402 |             1.385 |
| Granite4.1-8B [ac]          | multilingual | 1.160 |           1.791 |             1.792 |
| Llama3.2-1B [ac]            | multilingual | 1.167 |           6.528 |             6.706 |
| Qwen3.5-2B [ac]             | multilingual | 1.181 |           2.523 |             2.517 |
| TR-Gemma-9B [rank-xz]       | turkish      | 1.200 |           0.612 |             0.607 |
| EuroLLM1.5-9B [rank-xz]     | multilingual | 1.209 |           1.999 |             1.973 |
| Kumru-2B [rank-xz]          | turkish      | 1.241 |           7.506 |             7.413 |
| Bilge-9B [rank-zlib]        | turkish      | 1.246 |           1.403 |             1.387 |
| Gemma2-9B [rank-xz]         | multilingual | 1.247 |           0.562 |             0.558 |
| Gemma3-270M [ac]            | multilingual | 1.280 |           3.392 |             3.425 |
| Ministral3-8B [rank-xz]     | multilingual | 1.296 |           2.117 |             2.102 |
| TR-GPT2-774M [rank-xz]      | turkish      | 1.297 |           7.709 |             7.413 |
| LFM3-1.7B [ac]              | multilingual | 1.305 |           3.684 |             3.677 |
| Qwen3.5-9B [rank-xz]        | multilingual | 1.306 |           0.718 |             0.713 |
| TR-Llama-8B [rank-xz]       | turkish      | 1.310 |           2.542 |             2.544 |
| Granite4.1-3B [ac]          | multilingual | 1.313 |           2.255 |             2.296 |
| TR-GPT2-355M [rank-xz]      | turkish      | 1.327 |          12.243 |            11.737 |
| TR-Gemma-9B [rank-zlib]     | turkish      | 1.332 |           0.582 |             0.598 |
| LFM2.5-2.6B [ac]            | multilingual | 1.335 |           3.772 |             3.781 |
| Gemma4-E2B [rank-xz]        | multilingual | 1.343 |           1.703 |             1.678 |
| EuroLLM1.5-9B [rank-zlib]   | multilingual | 1.350 |           2.007 |             1.974 |
| Llama3-8B [rank-xz]         | multilingual | 1.355 |           0.946 |             0.940 |
| Kumru-2B [rank-zlib]        | turkish      | 1.365 |           7.561 |             7.421 |
| Qwen3.5-0.8B [ac]           | multilingual | 1.369 |           2.554 |             2.559 |
| Gemma2-9B [rank-zlib]       | multilingual | 1.386 |           0.561 |             0.558 |
| Gemma3-1B [rank-xz]         | multilingual | 1.393 |           2.621 |             2.465 |
| Qwen3-0.6B [ac]             | multilingual | 1.402 |           4.072 |             4.043 |
| Qwen3.5-4B [rank-xz]        | multilingual | 1.405 |           1.295 |             1.302 |
| Ministral3-3B [rank-xz]     | multilingual | 1.408 |           2.543 |             2.540 |
| Olmo3-7B [ac]               | english      | 1.415 |           0.684 |             0.688 |
| TR-GPT2-124M [rank-xz]      | turkish      | 1.427 |          19.953 |            18.462 |
| TR-GPT2-774M [rank-zlib]    | turkish      | 1.429 |           7.736 |             7.469 |
| Ministral3-8B [rank-zlib]   | multilingual | 1.444 |           2.119 |             2.103 |
| TR-Llama-8B [rank-zlib]     | turkish      | 1.452 |           2.544 |             2.544 |
| Qwen3.5-9B [rank-zlib]      | multilingual | 1.452 |           0.720 |             0.713 |
| TR-GPT2-355M [rank-zlib]    | turkish      | 1.467 |          12.191 |            11.553 |
| Gemma4-E2B [rank-zlib]      | multilingual | 1.489 |           1.703 |             1.676 |
| Llama3-8B [rank-zlib]       | multilingual | 1.501 |           0.967 |             0.955 |
| Llama3.2-1B [rank-xz]       | multilingual | 1.529 |           6.120 |             6.111 |
| Gemma3-1B [rank-zlib]       | multilingual | 1.549 |           2.608 |             2.533 |
| Qwen3.5-2B [rank-xz]        | multilingual | 1.550 |           2.280 |             2.242 |
| Granite4.0-1B [ac]          | multilingual | 1.555 |           2.903 |             2.851 |
| SmolLM3-3B [ac]             | english      | 1.556 |           2.689 |             2.694 |
| Granite4.1-8B [rank-xz]     | multilingual | 1.562 |           1.723 |             1.722 |
| Qwen3.5-4B [rank-zlib]      | multilingual | 1.564 |           1.241 |             1.232 |
| TR-GPT2-124M [rank-zlib]    | turkish      | 1.566 |          20.522 |            18.476 |
| Ministral3-3B [rank-zlib]   | multilingual | 1.566 |           2.661 |             2.492 |
| Qwen2.5-0.5B [ac]           | multilingual | 1.591 |           5.646 |             5.555 |
| Gemma3-270M [rank-xz]       | multilingual | 1.669 |           1.930 |             0.282 |
| Llama3.2-1B [rank-zlib]     | multilingual | 1.690 |           5.994 |             5.877 |
| LFM3-1.7B [rank-xz]         | multilingual | 1.696 |           3.596 |             3.501 |
| LFM2.5-2.6B [rank-xz]       | multilingual | 1.721 |           3.624 |             3.471 |
| Qwen3.5-2B [rank-zlib]      | multilingual | 1.722 |           2.290 |             2.243 |
| Granite4.1-3B [rank-xz]     | multilingual | 1.740 |           2.203 |             2.191 |
| Granite4.1-8B [rank-zlib]   | multilingual | 1.747 |           1.720 |             1.722 |
| Qwen3.5-0.8B [rank-xz]      | multilingual | 1.777 |           2.329 |             2.232 |
| Qwen3-0.6B [rank-xz]        | multilingual | 1.849 |           3.864 |             3.720 |
| Gemma3-270M [rank-zlib]     | multilingual | 1.850 |           3.261 |             0.259 |
| LFM3-1.7B [rank-zlib]       | multilingual | 1.874 |           3.610 |             3.504 |
| Olmo3-7B [rank-xz]          | english      | 1.875 |           0.702 |             0.688 |
| ts_zip (CPU)                | classic      | 1.892 |           0.608 |             0.595 |
| LFM2.5-2.6B [rank-zlib]     | multilingual | 1.897 |           3.614 |             3.473 |
| Granite4.1-3B [rank-zlib]   | multilingual | 1.939 |           2.295 |             2.184 |
| SmolLM3-3B [rank-xz]        | english      | 1.959 |           2.579 |             2.650 |
| Qwen3.5-0.8B [rank-zlib]    | multilingual | 1.967 |           2.325 |             2.231 |
| SmolLM2-360M [ac]           | english      | 1.984 |           5.257 |             5.083 |
| Granite4.0-1B [rank-xz]     | multilingual | 2.042 |           2.681 |             2.664 |
| Qwen3-0.6B [rank-zlib]      | multilingual | 2.042 |           3.856 |             3.697 |
| Qwen2.5-0.5B [rank-xz]      | multilingual | 2.063 |           4.750 |             4.607 |
| Olmo3-7B [rank-zlib]        | english      | 2.082 |           0.695 |             0.693 |
| Granite4.0-350M [ac]        | multilingual | 2.100 |           4.061 |             4.047 |
| LFM2.5-1.2B [ac]            | multilingual | 2.142 |           6.392 |             6.494 |
| SmolLM3-3B [rank-zlib]      | english      | 2.157 |           2.580 |             2.518 |
| Granite4.0-1B [rank-zlib]   | multilingual | 2.263 |           2.725 |             2.677 |
| Qwen2.5-0.5B [rank-zlib]    | multilingual | 2.275 |           4.712 |             4.586 |
| SmolLM2-135M [ac]           | english      | 2.321 |           5.410 |             5.401 |
| paq8px -9L                  | classic      | 2.352 |           4.149 |             4.183 |
| cmix v21                    | classic      | 2.382 |           1.382 |             1.345 |
| LFM2.5-350M [ac]            | multilingual | 2.574 |           6.562 |             6.663 |
| SmolLM2-360M [rank-xz]      | english      | 2.593 |           4.703 |             4.531 |
| ppmd o6                     | classic      | 2.605 |       11272.438 |          9701.685 |
| Granite4.0-350M [rank-xz]   | multilingual | 2.680 |           3.833 |             3.499 |
| LFM2.5-230M [ac]            | multilingual | 2.705 |           7.374 |             7.423 |
| LFM2.5-1.2B [rank-xz]       | multilingual | 2.735 |           5.794 |             5.435 |
| SmolLM2-360M [rank-zlib]    | english      | 2.866 |           4.841 |             4.565 |
| bzip2 -9                    | classic      | 2.907 |       23143.720 |         46533.373 |
| Granite4.0-350M [rank-zlib] | multilingual | 2.943 |           3.703 |             3.515 |
| SmolLM2-135M [rank-xz]      | english      | 2.973 |           5.516 |             0.911 |
| LFM2.5-1.2B [rank-zlib]     | multilingual | 3.016 |           5.765 |             5.435 |
| brotli -11                  | classic      | 3.017 |        1325.090 |        370836.068 |
| xz -9e                      | classic      | 3.132 |        1772.422 |         74060.445 |
| zstd -22                    | classic      | 3.182 |        7499.191 |       1384412.356 |
| LFM2.5-350M [rank-xz]       | multilingual | 3.226 |           6.262 |             5.681 |
| SmolLM2-135M [rank-zlib]    | english      | 3.261 |           5.491 |             0.912 |
| GPT2-124M [ac]              | english      | 3.297 |           9.946 |            10.147 |
| gzip -9                     | classic      | 3.344 |       37411.892 |        335006.623 |
| LFM2.5-230M [rank-xz]       | multilingual | 3.355 |           6.781 |             6.091 |
| LFM2.5-350M [rank-zlib]     | multilingual | 3.531 |           6.153 |             5.741 |
| LFM2.5-230M [rank-zlib]     | multilingual | 3.671 |           6.796 |             6.089 |
| nncp (CPU)                  | classic      | 3.969 |           5.952 |             5.800 |
| GPT2-124M [rank-xz]         | english      | 4.032 |           9.120 |             8.355 |
| GPT2-124M [rank-zlib]       | english      | 4.415 |           9.130 |             8.398 |

### Layer 3 - real codec on lit_tr (first 64 KB) vs. classic compressors

| label                | group        |   bpb |   compress KB/s |   decompress KB/s |
|:---------------------|:-------------|------:|----------------:|------------------:|
| Kumru-2B [ac]        | turkish      | 1.149 |           7.541 |             7.561 |
| Bilge-9B [ac]        | turkish      | 1.217 |           1.048 |             1.048 |
| TR-GPT2-774M [ac]    | turkish      | 1.225 |           7.127 |             7.137 |
| EuroLLM1.5-9B [ac]   | multilingual | 1.233 |           1.704 |             1.705 |
| TR-Gemma-9B [ac]     | turkish      | 1.249 |           0.587 |             0.582 |
| TR-GPT2-355M [ac]    | turkish      | 1.284 |          11.681 |            11.652 |
| Qwen3.5-9B [ac]      | multilingual | 1.315 |           0.611 |             0.611 |
| Gemma2-9B [ac]       | multilingual | 1.322 |           0.555 |             0.554 |
| Ministral3-8B [ac]   | multilingual | 1.356 |           1.952 |             1.953 |
| Gemma4-E2B [ac]      | multilingual | 1.360 |           1.802 |             1.800 |
| Llama3-8B [ac]       | multilingual | 1.385 |           0.916 |             0.907 |
| Gemma3-1B [ac]       | multilingual | 1.429 |           2.653 |             2.667 |
| Qwen3.5-4B [ac]      | multilingual | 1.433 |           1.259 |             1.259 |
| TR-GPT2-124M [ac]    | turkish      | 1.479 |          19.082 |            19.238 |
| Ministral3-3B [ac]   | multilingual | 1.488 |           2.340 |             2.332 |
| TR-Llama-8B [ac]     | turkish      | 1.553 |           2.125 |             2.134 |
| Qwen3.5-2B [ac]      | multilingual | 1.592 |           2.366 |             2.368 |
| Llama3.2-1B [ac]     | multilingual | 1.596 |           6.208 |             5.939 |
| Granite4.1-8B [ac]   | multilingual | 1.671 |           1.740 |             1.755 |
| Gemma3-270M [ac]     | multilingual | 1.700 |           3.297 |             3.237 |
| Qwen3.5-0.8B [ac]    | multilingual | 1.798 |           2.486 |             2.485 |
| Granite4.1-3B [ac]   | multilingual | 1.823 |           2.266 |             2.268 |
| Qwen3-0.6B [ac]      | multilingual | 1.829 |           4.010 |             4.172 |
| Olmo3-7B [ac]        | english      | 1.876 |           0.634 |             0.639 |
| SmolLM3-3B [ac]      | english      | 1.925 |           2.656 |             2.651 |
| LFM3-1.7B [ac]       | multilingual | 1.940 |           3.445 |             3.435 |
| LFM2.5-2.6B [ac]     | multilingual | 1.941 |           3.193 |             3.194 |
| Qwen2.5-0.5B [ac]    | multilingual | 2.004 |           5.384 |             5.563 |
| Granite4.0-1B [ac]   | multilingual | 2.049 |           2.861 |             2.814 |
| ts_zip (CPU)         | classic      | 2.214 |           0.696 |             0.703 |
| paq8px -9L           | classic      | 2.226 |           4.275 |             4.274 |
| cmix v21             | classic      | 2.254 |           1.354 |             1.356 |
| SmolLM2-360M [ac]    | english      | 2.264 |           5.254 |             5.203 |
| Granite4.0-350M [ac] | multilingual | 2.464 |           4.016 |             4.010 |
| ppmd o6              | classic      | 2.493 |       12246.939 |         10383.849 |
| LFM2.5-1.2B [ac]     | multilingual | 2.539 |           6.359 |             6.366 |
| SmolLM2-135M [ac]    | english      | 2.575 |           5.334 |             5.387 |
| bzip2 -9             | classic      | 2.767 |       23944.427 |         49079.570 |
| LFM2.5-350M [ac]     | multilingual | 2.871 |           6.355 |             6.401 |
| brotli -11           | classic      | 2.971 |        1491.332 |        413507.845 |
| LFM2.5-230M [ac]     | multilingual | 2.990 |           6.948 |             6.960 |
| xz -9e               | classic      | 3.051 |        1778.203 |         76777.760 |
| zstd -22             | classic      | 3.081 |        7546.699 |       1302354.948 |
| gzip -9              | classic      | 3.231 |       37205.533 |        317461.770 |
| GPT2-124M [ac]       | english      | 3.317 |          10.171 |             9.884 |
| nncp (CPU)           | classic      | 3.880 |           6.139 |             6.069 |

### Layer 3 - real codec on talk_tr (first 64 KB) vs. classic compressors

| label                | group        |   bpb |   compress KB/s |   decompress KB/s |
|:---------------------|:-------------|------:|----------------:|------------------:|
| EuroLLM1.5-9B [ac]   | multilingual | 1.037 |           1.732 |             1.734 |
| Kumru-2B [ac]        | turkish      | 1.047 |           7.603 |             7.614 |
| Bilge-9B [ac]        | turkish      | 1.047 |           1.142 |             1.143 |
| TR-GPT2-774M [ac]    | turkish      | 1.073 |           7.491 |             7.506 |
| TR-Gemma-9B [ac]     | turkish      | 1.075 |           0.595 |             0.586 |
| TR-GPT2-355M [ac]    | turkish      | 1.099 |          11.918 |            12.088 |
| Gemma2-9B [ac]       | multilingual | 1.114 |           0.559 |             0.558 |
| Qwen3.5-9B [ac]      | multilingual | 1.119 |           0.704 |             0.703 |
| Gemma4-E2B [ac]      | multilingual | 1.145 |           1.815 |             1.813 |
| Ministral3-8B [ac]   | multilingual | 1.151 |           1.965 |             1.966 |
| Llama3-8B [ac]       | multilingual | 1.168 |           0.910 |             0.907 |
| Qwen3.5-4B [ac]      | multilingual | 1.196 |           1.308 |             1.322 |
| Gemma3-1B [ac]       | multilingual | 1.206 |           2.776 |             2.749 |
| Ministral3-3B [ac]   | multilingual | 1.247 |           2.363 |             2.364 |
| TR-GPT2-124M [ac]    | turkish      | 1.275 |          21.343 |            21.435 |
| Qwen3.5-2B [ac]      | multilingual | 1.323 |           2.483 |             2.483 |
| TR-Llama-8B [ac]     | turkish      | 1.326 |           2.359 |             2.359 |
| Llama3.2-1B [ac]     | multilingual | 1.335 |           6.543 |             6.522 |
| Granite4.1-8B [ac]   | multilingual | 1.352 |           1.717 |             1.755 |
| Gemma3-270M [ac]     | multilingual | 1.431 |           3.196 |             3.209 |
| Granite4.1-3B [ac]   | multilingual | 1.490 |           2.315 |             2.284 |
| Qwen3.5-0.8B [ac]    | multilingual | 1.491 |           2.525 |             2.515 |
| Olmo3-7B [ac]        | english      | 1.525 |           0.672 |             0.683 |
| Qwen3-0.6B [ac]      | multilingual | 1.543 |           4.236 |             4.161 |
| LFM2.5-2.6B [ac]     | multilingual | 1.568 |           3.536 |             3.539 |
| LFM3-1.7B [ac]       | multilingual | 1.611 |           3.664 |             3.659 |
| SmolLM3-3B [ac]      | english      | 1.635 |           2.673 |             2.675 |
| Granite4.0-1B [ac]   | multilingual | 1.670 |           2.895 |             2.896 |
| Qwen2.5-0.5B [ac]    | multilingual | 1.750 |           5.217 |             5.176 |
| SmolLM2-360M [ac]    | english      | 1.951 |           5.249 |             5.169 |
| ts_zip (CPU)         | classic      | 2.030 |           0.621 |             0.736 |
| Granite4.0-350M [ac] | multilingual | 2.122 |           4.123 |             4.044 |
| paq8px -9L           | classic      | 2.142 |           4.370 |             4.361 |
| cmix v21             | classic      | 2.166 |           1.461 |             1.470 |
| LFM2.5-1.2B [ac]     | multilingual | 2.194 |           6.362 |             6.378 |
| SmolLM2-135M [ac]    | english      | 2.267 |           5.406 |             5.337 |
| ppmd o6              | classic      | 2.446 |       12737.667 |         10256.954 |
| LFM2.5-350M [ac]     | multilingual | 2.608 |           6.432 |             6.385 |
| LFM2.5-230M [ac]     | multilingual | 2.729 |           6.902 |             6.930 |
| bzip2 -9             | classic      | 2.749 |       23006.943 |         49464.852 |
| brotli -11           | classic      | 2.818 |        1429.346 |        410965.065 |
| xz -9e               | classic      | 2.913 |        1786.045 |         78548.521 |
| zstd -22             | classic      | 2.960 |        6864.495 |       1361615.243 |
| gzip -9              | classic      | 3.106 |       40020.761 |        352757.016 |
| GPT2-124M [ac]       | english      | 3.192 |           9.914 |            10.005 |
| nncp (CPU)           | classic      | 4.037 |           6.086 |             6.092 |

### Layer 3 - real codec on wiki_en (first 64 KB) vs. classic compressors

| label                | group        |   bpb |   compress KB/s |   decompress KB/s |
|:---------------------|:-------------|------:|----------------:|------------------:|
| Llama3-8B [ac]       | multilingual | 0.790 |           0.964 |             0.983 |
| Gemma2-9B [ac]       | multilingual | 0.823 |           0.587 |             0.587 |
| EuroLLM1.5-9B [ac]   | multilingual | 0.824 |           1.947 |             1.946 |
| TR-Llama-8B [ac]     | turkish      | 0.825 |           3.242 |             3.259 |
| TR-Gemma-9B [ac]     | turkish      | 0.840 |           0.631 |             0.631 |
| Ministral3-8B [ac]   | multilingual | 0.841 |           2.401 |             2.403 |
| Qwen3.5-9B [ac]      | multilingual | 0.848 |           0.742 |             0.742 |
| Olmo3-7B [ac]        | english      | 0.864 |           0.873 |             0.883 |
| Granite4.1-8B [ac]   | multilingual | 0.866 |           2.275 |             2.280 |
| SmolLM3-3B [ac]      | english      | 0.874 |           3.638 |             3.655 |
| Qwen3.5-4B [ac]      | multilingual | 0.895 |           1.242 |             1.308 |
| Llama3.2-1B [ac]     | multilingual | 0.899 |           8.824 |             9.442 |
| Ministral3-3B [ac]   | multilingual | 0.907 |           2.688 |             2.696 |
| Gemma4-E2B [ac]      | multilingual | 0.917 |           2.104 |             2.093 |
| LFM2.5-2.6B [ac]     | multilingual | 0.922 |           3.847 |             3.856 |
| Granite4.1-3B [ac]   | multilingual | 0.926 |           2.462 |             2.454 |
| LFM3-1.7B [ac]       | multilingual | 0.952 |           3.754 |             3.757 |
| Gemma3-1B [ac]       | multilingual | 0.956 |           3.230 |             3.151 |
| Bilge-9B [ac]        | turkish      | 0.964 |           0.920 |             0.915 |
| Qwen3.5-2B [ac]      | multilingual | 0.978 |           2.580 |             2.580 |
| Granite4.0-1B [ac]   | multilingual | 1.008 |           3.193 |             3.124 |
| LFM2.5-1.2B [ac]     | multilingual | 1.019 |           7.223 |             7.275 |
| SmolLM2-360M [ac]    | english      | 1.037 |           5.514 |             5.566 |
| Qwen3-0.6B [ac]      | multilingual | 1.050 |           4.330 |             4.473 |
| Qwen2.5-0.5B [ac]    | multilingual | 1.073 |           5.796 |             5.579 |
| Qwen3.5-0.8B [ac]    | multilingual | 1.090 |           2.631 |             2.634 |
| Gemma3-270M [ac]     | multilingual | 1.120 |           3.930 |             3.814 |
| SmolLM2-135M [ac]    | english      | 1.161 |           5.599 |             5.656 |
| LFM2.5-350M [ac]     | multilingual | 1.174 |           7.326 |             7.355 |
| Granite4.0-350M [ac] | multilingual | 1.184 |           4.244 |             4.202 |
| LFM2.5-230M [ac]     | multilingual | 1.230 |           7.927 |             8.017 |
| ts_zip (CPU)         | classic      | 1.233 |           1.300 |             1.400 |
| Kumru-2B [ac]        | turkish      | 1.268 |           3.863 |             3.865 |
| GPT2-124M [ac]       | english      | 1.305 |          11.582 |            11.711 |
| TR-GPT2-774M [ac]    | turkish      | 1.675 |           4.027 |             4.037 |
| TR-GPT2-355M [ac]    | turkish      | 1.743 |           6.495 |             6.405 |
| TR-GPT2-124M [ac]    | turkish      | 1.975 |          10.990 |            10.696 |
| paq8px -9L           | classic      | 2.137 |           4.270 |             4.285 |
| cmix v21             | classic      | 2.153 |           1.475 |             1.492 |
| ppmd o6              | classic      | 2.532 |       12495.053 |         10507.663 |
| brotli -11           | classic      | 2.598 |        1374.197 |        350145.801 |
| bzip2 -9             | classic      | 2.837 |       22307.525 |         48121.712 |
| xz -9e               | classic      | 2.930 |        1804.805 |         76292.381 |
| zstd -22             | classic      | 3.024 |        7841.031 |       1480179.464 |
| gzip -9              | classic      | 3.182 |       36983.595 |        350209.036 |
| nncp (CPU)           | classic      | 4.186 |           3.768 |             3.769 |

### Layer 3 - real codec on wiki_tr (first 64 KB) vs. classic compressors

| label                       | group        |   bpb |   compress KB/s |   decompress KB/s |
|:----------------------------|:-------------|------:|----------------:|------------------:|
| EuroLLM1.5-9B [ac]          | multilingual | 0.746 |           1.830 |             1.833 |
| Bilge-9B [ac]               | turkish      | 0.776 |           1.141 |             1.142 |
| TR-Gemma-9B [ac]            | turkish      | 0.804 |           0.591 |             0.592 |
| Ministral3-8B [ac]          | multilingual | 0.811 |           2.058 |             2.063 |
| Gemma2-9B [ac]              | multilingual | 0.816 |           0.555 |             0.558 |
| Qwen3.5-9B [ac]             | multilingual | 0.828 |           0.705 |             0.704 |
| Llama3-8B [ac]              | multilingual | 0.856 |           0.954 |             0.923 |
| Kumru-2B [ac]               | turkish      | 0.858 |           7.371 |             7.380 |
| Gemma4-E2B [ac]             | multilingual | 0.893 |           1.815 |             1.810 |
| Ministral3-3B [ac]          | multilingual | 0.900 |           2.675 |             2.673 |
| Qwen3.5-4B [ac]             | multilingual | 0.907 |           1.327 |             1.328 |
| TR-Llama-8B [ac]            | turkish      | 0.914 |           2.359 |             2.360 |
| TR-GPT2-774M [ac]           | turkish      | 0.937 |           7.251 |             7.324 |
| Gemma3-1B [ac]              | multilingual | 0.956 |           2.777 |             2.803 |
| TR-GPT2-355M [ac]           | turkish      | 0.976 |          11.727 |            11.664 |
| Granite4.1-8B [ac]          | multilingual | 0.992 |           1.759 |             1.760 |
| EuroLLM1.5-9B [rank-xz]     | multilingual | 1.016 |           1.786 |             1.784 |
| Llama3.2-1B [ac]            | multilingual | 1.025 |           6.178 |             6.413 |
| Bilge-9B [rank-xz]          | turkish      | 1.036 |           1.124 |             1.123 |
| Qwen3.5-2B [ac]             | multilingual | 1.039 |           2.489 |             2.478 |
| TR-Gemma-9B [rank-xz]       | turkish      | 1.056 |           0.548 |             0.551 |
| Gemma2-9B [rank-xz]         | multilingual | 1.092 |           0.549 |             0.548 |
| Ministral3-8B [rank-xz]     | multilingual | 1.098 |           1.993 |             1.998 |
| LFM3-1.7B [ac]              | multilingual | 1.098 |           3.689 |             3.682 |
| Qwen3.5-9B [rank-xz]        | multilingual | 1.116 |           0.690 |             0.689 |
| LFM2.5-2.6B [ac]            | multilingual | 1.123 |           3.543 |             3.548 |
| EuroLLM1.5-9B [rank-zlib]   | multilingual | 1.139 |           1.790 |             1.784 |
| Bilge-9B [rank-zlib]        | turkish      | 1.140 |           1.126 |             1.123 |
| Llama3-8B [rank-xz]         | multilingual | 1.143 |           0.948 |             0.947 |
| TR-GPT2-124M [ac]           | turkish      | 1.151 |          19.610 |            20.389 |
| Granite4.1-3B [ac]          | multilingual | 1.152 |           2.370 |             2.320 |
| Kumru-2B [rank-xz]          | turkish      | 1.152 |           6.967 |             6.991 |
| TR-Gemma-9B [rank-zlib]     | turkish      | 1.183 |           0.552 |             0.552 |
| Gemma4-E2B [rank-xz]        | multilingual | 1.197 |           1.679 |             1.671 |
| Gemma3-270M [ac]            | multilingual | 1.198 |           3.384 |             3.382 |
| TR-Llama-8B [rank-xz]       | turkish      | 1.205 |           2.287 |             2.304 |
| Ministral3-3B [rank-xz]     | multilingual | 1.207 |           2.535 |             2.529 |
| Qwen3.5-4B [rank-xz]        | multilingual | 1.210 |           1.230 |             1.236 |
| Gemma2-9B [rank-zlib]       | multilingual | 1.224 |           0.548 |             0.548 |
| TR-GPT2-774M [rank-xz]      | turkish      | 1.228 |           7.070 |             6.938 |
| Ministral3-8B [rank-zlib]   | multilingual | 1.231 |           1.993 |             2.000 |
| Qwen3.5-0.8B [ac]           | multilingual | 1.232 |           2.545 |             2.530 |
| Qwen3.5-9B [rank-zlib]      | multilingual | 1.246 |           0.690 |             0.689 |
| Olmo3-7B [ac]               | english      | 1.266 |           0.690 |             0.692 |
| Gemma3-1B [rank-xz]         | multilingual | 1.269 |           2.517 |             2.475 |
| TR-GPT2-355M [rank-xz]      | turkish      | 1.271 |          11.119 |            11.045 |
| Kumru-2B [rank-zlib]        | turkish      | 1.280 |           7.041 |             6.992 |
| Llama3-8B [rank-zlib]       | multilingual | 1.282 |           0.928 |             0.931 |
| Qwen3-0.6B [ac]             | multilingual | 1.292 |           4.030 |             4.061 |
| TR-Llama-8B [rank-zlib]     | turkish      | 1.339 |           2.290 |             2.303 |
| Gemma4-E2B [rank-zlib]      | multilingual | 1.341 |           1.665 |             1.676 |
| Granite4.1-8B [rank-xz]     | multilingual | 1.345 |           1.706 |             1.719 |
| Ministral3-3B [rank-zlib]   | multilingual | 1.348 |           2.538 |             2.535 |
| Qwen3.5-4B [rank-zlib]      | multilingual | 1.349 |           1.235 |             1.239 |
| Llama3.2-1B [rank-xz]       | multilingual | 1.352 |           5.946 |             6.034 |
| TR-GPT2-774M [rank-zlib]    | turkish      | 1.360 |           7.045 |             6.989 |
| Qwen3.5-2B [rank-xz]        | multilingual | 1.370 |           2.233 |             2.245 |
| SmolLM3-3B [ac]             | english      | 1.382 |           2.685 |             2.703 |
| TR-GPT2-355M [rank-zlib]    | turkish      | 1.407 |          10.763 |            10.758 |
| Gemma3-1B [rank-zlib]       | multilingual | 1.415 |           2.569 |             2.494 |
| Granite4.0-1B [ac]          | multilingual | 1.416 |           2.855 |             2.849 |
| TR-GPT2-124M [rank-xz]      | turkish      | 1.432 |          17.532 |            16.889 |
| LFM3-1.7B [rank-xz]         | multilingual | 1.437 |           3.555 |             3.529 |
| LFM2.5-2.6B [rank-xz]       | multilingual | 1.466 |           3.372 |             3.313 |
| Qwen2.5-0.5B [ac]           | multilingual | 1.477 |           5.311 |             5.249 |
| Llama3.2-1B [rank-zlib]     | multilingual | 1.501 |           6.132 |             6.061 |
| Granite4.1-8B [rank-zlib]   | multilingual | 1.510 |           1.719 |             1.723 |
| Qwen3.5-2B [rank-zlib]      | multilingual | 1.529 |           2.245 |             2.249 |
| Granite4.1-3B [rank-xz]     | multilingual | 1.544 |           2.316 |             2.314 |
| Gemma3-270M [rank-xz]       | multilingual | 1.569 |           3.110 |             0.276 |
| TR-GPT2-124M [rank-zlib]    | turkish      | 1.581 |          17.946 |            16.739 |
| LFM3-1.7B [rank-zlib]       | multilingual | 1.605 |           3.536 |             3.555 |
| Qwen3.5-0.8B [rank-xz]      | multilingual | 1.609 |           2.274 |             2.222 |
| LFM2.5-2.6B [rank-zlib]     | multilingual | 1.637 |           3.350 |             3.314 |
| Olmo3-7B [rank-xz]          | english      | 1.681 |           0.665 |             0.663 |
| Qwen3-0.6B [rank-xz]        | multilingual | 1.701 |           3.694 |             3.737 |
| Granite4.1-3B [rank-zlib]   | multilingual | 1.728 |           2.219 |             2.313 |
| Gemma3-270M [rank-zlib]     | multilingual | 1.741 |           2.976 |             0.273 |
| SmolLM3-3B [rank-xz]        | english      | 1.755 |           2.582 |             2.542 |
| Qwen3.5-0.8B [rank-zlib]    | multilingual | 1.792 |           2.301 |             2.238 |
| SmolLM2-360M [ac]           | english      | 1.847 |           4.881 |             4.992 |
| Granite4.0-1B [rank-xz]     | multilingual | 1.860 |           2.671 |             2.668 |
| Olmo3-7B [rank-zlib]        | english      | 1.874 |           0.675 |             0.674 |
| Qwen3-0.6B [rank-zlib]      | multilingual | 1.893 |           3.705 |             3.832 |
| Qwen2.5-0.5B [rank-xz]      | multilingual | 1.915 |           4.676 |             4.496 |
| Granite4.0-350M [ac]        | multilingual | 1.925 |           4.037 |             4.067 |
| LFM2.5-1.2B [ac]            | multilingual | 1.932 |           6.420 |             6.421 |
| ts_zip (CPU)                | classic      | 1.935 |           0.923 |             0.947 |
| SmolLM3-3B [rank-zlib]      | english      | 1.943 |           2.579 |             2.537 |
| Granite4.0-1B [rank-zlib]   | multilingual | 2.071 |           2.698 |             2.668 |
| Qwen2.5-0.5B [rank-zlib]    | multilingual | 2.123 |           4.709 |             4.538 |
| paq8px -9L                  | classic      | 2.129 |           4.286 |             4.140 |
| SmolLM2-135M [ac]           | english      | 2.142 |           5.485 |             5.566 |
| cmix v21                    | classic      | 2.153 |           1.187 |             1.295 |
| LFM2.5-350M [ac]            | multilingual | 2.354 |           6.657 |             6.606 |
| SmolLM2-360M [rank-xz]      | english      | 2.413 |           4.886 |             4.718 |
| Granite4.0-350M [rank-xz]   | multilingual | 2.465 |           3.822 |             3.614 |
| ppmd o6                     | classic      | 2.466 |       12377.671 |         10324.917 |
| LFM2.5-230M [ac]            | multilingual | 2.473 |           7.342 |             7.436 |
| LFM2.5-1.2B [rank-xz]       | multilingual | 2.483 |           5.700 |             5.657 |
| SmolLM2-360M [rank-zlib]    | english      | 2.684 |           5.024 |             4.702 |
| Granite4.0-350M [rank-zlib] | multilingual | 2.721 |           3.793 |             3.547 |
| SmolLM2-135M [rank-xz]      | english      | 2.745 |           5.384 |             0.900 |
| LFM2.5-1.2B [rank-zlib]     | multilingual | 2.760 |           5.841 |             5.571 |
| brotli -11                  | classic      | 2.778 |        1379.034 |        411962.351 |
| bzip2 -9                    | classic      | 2.796 |       23124.411 |         49262.790 |
| xz -9e                      | classic      | 2.890 |        1840.809 |         78852.693 |
| zstd -22                    | classic      | 2.952 |        8051.962 |       1485746.088 |
| LFM2.5-350M [rank-xz]       | multilingual | 2.968 |           6.059 |             5.806 |
| GPT2-124M [ac]              | english      | 2.997 |           9.992 |            10.119 |
| SmolLM2-135M [rank-zlib]    | english      | 3.040 |           5.017 |             0.891 |
| gzip -9                     | classic      | 3.095 |       44348.018 |        353561.855 |
| LFM2.5-230M [rank-xz]       | multilingual | 3.097 |           6.756 |             6.283 |
| LFM2.5-350M [rank-zlib]     | multilingual | 3.268 |           6.124 |             5.794 |
| LFM2.5-230M [rank-zlib]     | multilingual | 3.412 |           6.845 |             6.315 |
| GPT2-124M [rank-xz]         | english      | 3.665 |           9.173 |             8.651 |
| GPT2-124M [rank-zlib]       | english      | 4.032 |           9.328 |             8.533 |
| nncp (CPU)                  | classic      | 4.134 |           3.489 |             3.674 |

### Layer 3 - real codec on wiki_tr_new (first 64 KB) vs. classic compressors

| label                | group        |   bpb |   compress KB/s |   decompress KB/s |
|:---------------------|:-------------|------:|----------------:|------------------:|
| Bilge-9B [ac]        | turkish      | 0.881 |           1.385 |             1.387 |
| EuroLLM1.5-9B [ac]   | multilingual | 0.912 |           2.057 |             2.057 |
| Qwen3.5-9B [ac]      | multilingual | 0.938 |           0.736 |             0.736 |
| TR-Gemma-9B [ac]     | turkish      | 0.946 |           0.603 |             0.607 |
| Ministral3-8B [ac]   | multilingual | 0.950 |           2.062 |             2.063 |
| Gemma2-9B [ac]       | multilingual | 0.968 |           0.571 |             0.572 |
| Kumru-2B [ac]        | turkish      | 1.005 |           7.750 |             7.745 |
| Qwen3.5-4B [ac]      | multilingual | 1.031 |           1.379 |             1.381 |
| Llama3-8B [ac]       | multilingual | 1.037 |           0.934 |             0.922 |
| Ministral3-3B [ac]   | multilingual | 1.050 |           2.670 |             2.672 |
| Gemma4-E2B [ac]      | multilingual | 1.056 |           1.840 |             1.834 |
| TR-Llama-8B [ac]     | turkish      | 1.062 |           2.617 |             2.616 |
| TR-GPT2-774M [ac]    | turkish      | 1.092 |           7.934 |             7.949 |
| TR-GPT2-355M [ac]    | turkish      | 1.111 |          12.604 |            12.526 |
| Gemma3-1B [ac]       | multilingual | 1.140 |           2.871 |             2.840 |
| Granite4.1-8B [ac]   | multilingual | 1.145 |           1.787 |             1.773 |
| Qwen3.5-2B [ac]      | multilingual | 1.171 |           2.521 |             2.519 |
| Llama3.2-1B [ac]     | multilingual | 1.222 |           6.479 |             6.028 |
| TR-GPT2-124M [ac]    | turkish      | 1.242 |          21.605 |            22.008 |
| Granite4.1-3B [ac]   | multilingual | 1.266 |           2.313 |             2.307 |
| Qwen3-0.6B [ac]      | multilingual | 1.325 |           4.082 |             4.052 |
| Olmo3-7B [ac]        | english      | 1.331 |           0.714 |             0.693 |
| LFM2.5-2.6B [ac]     | multilingual | 1.335 |           3.755 |             3.762 |
| Qwen3.5-0.8B [ac]    | multilingual | 1.340 |           2.557 |             2.569 |
| LFM3-1.7B [ac]       | multilingual | 1.346 |           3.677 |             3.673 |
| Gemma3-270M [ac]     | multilingual | 1.367 |           3.451 |             3.400 |
| Granite4.0-1B [ac]   | multilingual | 1.448 |           2.883 |             2.892 |
| SmolLM3-3B [ac]      | english      | 1.479 |           2.615 |             2.685 |
| Qwen2.5-0.5B [ac]    | multilingual | 1.562 |           5.353 |             5.324 |
| paq8px -9L           | classic      | 1.741 |           4.242 |             4.318 |
| cmix v21             | classic      | 1.761 |           1.395 |             1.489 |
| SmolLM2-360M [ac]    | english      | 1.839 |           5.154 |             5.199 |
| Granite4.0-350M [ac] | multilingual | 1.871 |           4.058 |             4.084 |
| ts_zip (CPU)         | classic      | 1.918 |           0.933 |             0.956 |
| ppmd o6              | classic      | 1.964 |       14072.921 |         10943.370 |
| LFM2.5-1.2B [ac]     | multilingual | 2.062 |           6.443 |             6.483 |
| SmolLM2-135M [ac]    | english      | 2.125 |           5.422 |             5.460 |
| bzip2 -9             | classic      | 2.227 |       23818.996 |         57253.479 |
| LFM2.5-350M [ac]     | multilingual | 2.383 |           6.682 |             6.681 |
| brotli -11           | classic      | 2.387 |        1515.554 |        534486.925 |
| xz -9e               | classic      | 2.466 |        1864.087 |         95407.330 |
| zstd -22             | classic      | 2.490 |        6725.651 |       1807909.587 |
| LFM2.5-230M [ac]     | multilingual | 2.501 |           7.324 |             7.466 |
| gzip -9              | classic      | 2.655 |       39615.188 |        404930.023 |
| GPT2-124M [ac]       | english      | 3.108 |           9.997 |            10.069 |
| nncp (CPU)           | classic      | 3.798 |           3.450 |             3.418 |
