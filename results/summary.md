# Results

Coverage = share of paraphrases the grammar accepts with the seed's exact intent and slots,
over paraphrases of plausible seeds. Paraphrases: 354 from 59 seeds (gemini-3.8-flash-high).

| grammar | split | scored | coverage | covered | covered_drift | new_words | new_structure | implausible_seed | implausible accepted |
|---|---|---|---|---|---|---|---|---|---|
| v1 | dev | 180 | **4.4%** | 8 | 0 | 141 | 31 | 6 | 0 / 6 |
| v1 | test | 138 | **5.8%** | 8 | 0 | 109 | 21 | 30 | 2 / 30 |
| v2 | dev | 180 | **92.2%** | 166 | 0 | 6 | 8 | 6 | 0 / 6 |
| v2 | test | 138 | **77.5%** | 107 | 0 | 13 | 18 | 30 | 0 / 30 |

## v2 coverage by intent (test split)

| intent | coverage |
|---|---|
| call | 100% |
| cancel_alarm | 17% |
| message | 92% |
| play_music | 71% |
| rain_check | 100% |
| set_alarm | 75% |
| weather | 53% |
