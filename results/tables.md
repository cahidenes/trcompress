# Result tables

### Layer 1 - tokenizers on FLORES (Turkish unless noted)

| tokenizer      | also used by                                   | group        |   vocab |   % vocab w/ TR chars |   TR tok/1k words |   EN tok/1k words |   TR/EN |   fertility |   % words split |   bytes/token | lossless   |
|:---------------|:-----------------------------------------------|:-------------|--------:|----------------------:|------------------:|------------------:|--------:|------------:|----------------:|--------------:|:-----------|
| BERTurk        |                                                | turkish      |   32000 |                 39.60 |           1508.00 |           2113.00 |    0.58 |        1.33 |           25.40 |          5.41 | False      |
| TR-GPT2-124M   | TR-GPT2-355M, TR-GPT2-774M                     | turkish      |   50257 |                 42.10 |           1512.00 |           1948.00 |    0.63 |        1.29 |           22.50 |          5.40 | True       |
| Kumru-2B       |                                                | turkish      |   50176 |                 45.00 |           1520.00 |           1940.00 |    0.64 |        1.47 |           35.80 |          5.37 | True       |
| XLM-R          |                                                | multilingual |  250002 |                  2.40 |           1744.00 |           1368.00 |    1.04 |        1.58 |           42.20 |          4.68 | False      |
| XGLM-564M      |                                                | multilingual |  256008 |                  2.30 |           1759.00 |           1283.00 |    1.12 |        1.58 |           44.60 |          4.64 | False      |
| Trendyol-7B    |                                                | turkish      |   44222 |                 13.60 |           2006.00 |           1410.00 |    1.16 |        1.78 |           42.80 |          4.07 | True       |
| mT5            |                                                | multilingual |  250100 |                  1.60 |           2067.00 |           1507.00 |    1.12 |        1.90 |           67.40 |          3.95 | False      |
| TR-Llama-8B    |                                                | turkish      |  128256 |                  1.40 |           2085.00 |           1215.00 |    1.40 |        1.92 |           52.90 |          3.91 | True       |
| Llama3.2-1B    | Llama3.2-3B, Llama3.1-8B                       | multilingual |  128256 |                  1.40 |           2085.00 |           1215.00 |    1.40 |        1.92 |           52.90 |          3.91 | True       |
| Gemma3-270M    | Gemma3-1B, Gemma3-4B                           | multilingual |  262145 |                  0.90 |           2089.00 |           1261.00 |    1.35 |        1.84 |           54.10 |          3.91 | True       |
| GPT-4o (o200k) |                                                | multilingual |  200019 |                  1.10 |           2103.00 |           1202.00 |    1.43 |        1.94 |           58.40 |          3.88 | True       |
| TR-Gemma-9B    | Gemma2-2B                                      | turkish      |  256000 |                  1.10 |           2134.00 |           1258.00 |    1.38 |        1.89 |           55.90 |          3.82 | True       |
| mGPT-1.3B      |                                                | multilingual |  100000 |                  2.00 |           2315.00 |           1327.00 |    1.42 |        2.09 |           62.80 |          3.53 | True       |
| Qwen2.5-0.5B   | Qwen2.5-1.5B, Qwen2.5-3B, Qwen2.5-7B           | multilingual |  151665 |                  1.00 |           2454.00 |           1236.00 |    1.62 |        2.29 |           67.20 |          3.33 | True       |
| Qwen3-0.6B     | Qwen3-1.7B, Qwen3-4B, Qwen3-8B, Trendyol-8B-T1 | multilingual |  151669 |                  1.00 |           2454.00 |           1236.00 |    1.62 |        2.29 |           67.20 |          3.33 | True       |
| GPT-4 (cl100k) |                                                | english      |  100277 |                  0.30 |           2857.00 |           1215.00 |    1.92 |        2.69 |           76.80 |          2.86 | True       |
| GPT2-124M      |                                                | english      |   50257 |                  0.10 |           3665.00 |           1256.00 |    2.38 |        3.43 |           82.70 |          2.23 | True       |
| SmolLM2-135M   | SmolLM2-360M                                   | english      |   49152 |                  0.10 |           3702.00 |           1288.00 |    2.34 |        3.45 |           84.30 |          2.20 | True       |
