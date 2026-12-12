# Results for the 20 development questions

Each method's column shows how many items it retained out of all items the FinQA annotators marked as evidence for that question. Complete coverage requires every marked item. The comparison columns show only marked items. A plus sign (+) identifies items only Qwen retained, and a minus sign (−) identifies items only the baseline retained. “Same” means both methods retained exactly the same marked items. Invalid replies score zero in the end-to-end analysis and preclude item-level comparisons.

| Case | Development question | Page items / budget | Qwen IDs | Qwen | TF-IDF | MiniLM | Qwen vs. TF-IDF | Qwen vs. MiniLM | Qwen time (s) |
|---:|---|---:|---|---:|---:|---:|---|---|---:|
| 01 | ETR/2015/page_131.pdf-1 | 27 / 13 | Valid | 3/3 | 3/3 | 2/3 | Same | + text_4 | 6.47 |
| 02 | STT/2009/page_73.pdf-1 | 20 / 10 | Valid | 1/1 | 1/1 | 1/1 | Same | Same | 2.66 |
| 03 | UA/2015/page_71.pdf-2 | 17 / 8 | Valid | 1/2 | 1/2 | 1/2 | Same | Same | 2.19 |
| 04 | PM/2018/page_24.pdf-3 | 15 / 7 | Valid | 1/2 | 2/2 | 2/2 | − table_6 | − table_6 | 1.99 |
| 05 | LKQ/2016/page_26.pdf-3 | 7 / 3 | Valid | 2/2 | 2/2 | 1/2 | Same | + table_3 | 1.57 |
| 06 | AAP/2012/page_12.pdf-2 | 27 / 13 | Valid | 1/1 | 1/1 | 1/1 | Same | Same | 3.23 |
| 07 | HIG/2011/page_188.pdf-3 | 25 / 12 | Valid | 3/3 | 3/3 | 3/3 | Same | Same | 3.15 |
| 08 | ABMD/2006/page_75.pdf-1 | 33 / 16 | Valid | 2/2 | 0/2 | 2/2 | + table_1 table_2 | Same | 3.33 |
| 09 | HOLX/2007/page_129.pdf-2 | 32 / 16 | Valid | 2/2 | 2/2 | 2/2 | Same | Same | 3.37 |
| 10 | MRO/2007/page_149.pdf-1 | 17 / 8 | Valid | 1/1 | 1/1 | 1/1 | Same | Same | 2.53 |
| 11 | IPG/2008/page_21.pdf-4 | 40 / 20 | Valid | 1/1 | 1/1 | 1/1 | Same | Same | 3.78 |
| 12 | IP/2007/page_75.pdf-2 | 32 / 16 | Valid | 2/2 | 2/2 | 2/2 | Same | Same | 4.09 |
| 13 | AMAT/2014/page_18.pdf-1 | 27 / 13 | Valid | 1/1 | 1/1 | 1/1 | Same | Same | 3.38 |
| 14 | PNC/2011/page_87.pdf-1 | 36 / 18 | Valid | 1/1 | 1/1 | 1/1 | Same | Same | 3.90 |
| 15 | ADBE/2018/page_86.pdf-3 | 40 / 20 | Valid | 2/2 | 2/2 | 0/2 | Same | + table_1 table_8 | 4.15 |
| 16 | PNC/2009/page_41.pdf-3 | 41 / 20 | Valid | 2/2 | 2/2 | 2/2 | Same | Same | 4.71 |
| 17 | ABMD/2007/page_52.pdf-1 | 38 / 19 | Valid | 2/2 | 2/2 | 2/2 | Same | Same | 4.08 |
| 18 | NKE/2016/page_37.pdf-1 | 60 / 30 | Valid | 1/1 | 1/1 | 1/1 | Same | Same | 7.61 |
| 19 | HII/2017/page_47.pdf-2 | 19 / 9 | Valid | 2/2 | 2/2 | 2/2 | Same | Same | 3.92 |
| 20 | ADI/2011/page_50.pdf-1 | 66 / 33 | Valid | 1/1 | 1/1 | 1/1 | Same | Same | 6.12 |
