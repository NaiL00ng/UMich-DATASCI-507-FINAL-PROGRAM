# FinQA manual audit worksheet

Cases appear in the order of the frozen sample. The project author approved all four entries for each of the 20 cases on 2026-12-10. The worksheet distinguishes the automatic score, whether each excerpt supports an answer, and the primary finding for each question. [Sampling rules](../verification/freeze_settings.json) · [Manual audit in the report](../final_program.pdf)

Each method keeps the top ⌊number of candidates × 50%⌋ items on the page. A ✓ marks an item within the budget and a × marks an item outside it. The number that follows is the rank, starting at 1. Marked items are the candidate IDs that the FinQA annotators identified as evidence. The manual audit explains whether each excerpt supports an answer, with item IDs, years, units and reasoning. Items with identical text but different IDs appear separately.

The full page includes all content extracted by FinQA, in the order of text before the table, the original table, and text after the table. The original table follows `table_ori`, with [empty] for blank cells and row numbers starting at 0. Some first rows contain data. In some tables, multiple rows form one candidate. Each case also includes the exact table text used for ranking, so the reader can see which column labels and years a retained row carries. The original PDF layout is omitted.

The worksheet uses the [frozen sample](../verification/final_results/test/audit_sample.csv), [archived test rankings](../verification/final_runs/test/rankings.jsonl.gz) and [pinned FinQA page text](https://github.com/czyssrs/FinQA/blob/0f16e2867befa6840783e58be38c9efb9229d742/dataset/test.json). The SHA-256 hashes of all three files match the [test manifest](../verification/final_results/test_manifest.json).

## Primary findings

Each question counts once. When findings overlap, apparent annotation problems take precedence, followed by ambiguity in the wording or time period. The remaining cases are classified by whether the retained information supports an answer.

| Primary finding per question | Cases | Count |
|---|---|---:|
| Alternative information or context in the excerpt supports the calculation | [08](#case-08), [12](#case-12), [14](#case-14), [16](#case-16), [17](#case-17) | 5 |
| At least one incomplete excerpt lacks a required input and no alternative was found | [04](#case-04), [06](#case-06), [10](#case-10), [11](#case-11), [13](#case-13), [15](#case-15), [19](#case-19) | 7 |
| An annotation points to an unrelated item, or the reference answer conflicts materially with the program | [01](#case-01), [03](#case-03), [07](#case-07), [09](#case-09), [20](#case-20) | 5 |
| The question and source page leave the intended measure or period ambiguous | [02](#case-02), [05](#case-05), [18](#case-18) | 3 |

## Contents

The groups below reflect which marked IDs fall within the budget. Sampling used prespecified quotas for each group, so the distribution of these 20 cases cannot estimate error frequencies across the test set.

| Case | Group | Question ID | Items retained | Marked items retained by TF-IDF | Marked items retained by MiniLM |
| --- | --- | --- | --- | --- | --- |
| [01](#case-01) | A | `DRE/2008/page_46.pdf-2` | 13/27 | 2/4 | 2/4 |
| [02](#case-02) | A | `DRE/2002/page_15.pdf-3` | 16/33 | 2/3 | 1/3 |
| [03](#case-03) | A | `GS/2015/page_188.pdf-4` | 20/40 | 1/2 | 1/2 |
| [04](#case-04) | A | `AON/2007/page_175.pdf-1` | 8/17 | 2/3 | 1/3 |
| [05](#case-05) | A | `DISCA/2011/page_49.pdf-4` | 8/16 | 0/2 | 1/2 |
| [06](#case-06) | A | `HUM/2017/page_118.pdf-3` | 5/11 | 1/5 | 2/5 |
| [07](#case-07) | A | `STT/2006/page_95.pdf-2` | 17/35 | 2/3 | 2/3 |
| [08](#case-08) | A | `PNC/2012/page_68.pdf-1` | 18/37 | 1/2 | 1/2 |
| [09](#case-09) | B | `ETR/2011/page_301.pdf-3` | 13/27 | 1/1 | 0/1 |
| [10](#case-10) | B | `DVN/2012/page_77.pdf-2` | 13/26 | 3/3 | 2/3 |
| [11](#case-11) | B | `IP/2006/page_31.pdf-3` | 19/39 | 2/2 | 1/2 |
| [12](#case-12) | B | `ETR/2003/page_157.pdf-2` | 10/21 | 2/2 | 1/2 |
| [13](#case-13) | B | `AAL/2013/page_172.pdf-1` | 13/26 | 2/2 | 1/2 |
| [14](#case-14) | C | `UNP/2010/page_21.pdf-1` | 7/14 | 2/3 | 3/3 |
| [15](#case-15) | C | `AAPL/2006/page_131.pdf-1` | 39/79 | 1/2 | 2/2 |
| [16](#case-16) | C | `DVN/2018/page_35.pdf-3` | 10/20 | 1/2 | 2/2 |
| [17](#case-17) | C | `PKG/2005/page_74.pdf-4` | 17/34 | 0/1 | 1/1 |
| [18](#case-18) | C | `MSI/2012/page_87.pdf-3` | 16/33 | 0/1 | 1/1 |
| [19](#case-19) | D | `CDNS/2018/page_66.pdf-3` | 13/26 | 0/2 | 0/2 |
| [20](#case-20) | D | `GS/2017/page_86.pdf-1` | 17/35 | 0/1 | 0/1 |

Tables and ranks come from the frozen data. The automatic score requires every original candidate ID marked for the question. Missing even one makes the excerpt incomplete. The manual audit separately assesses whether the retained text, table rows or calculations support an answer and gives the reasoning and relevant candidate IDs.

<a id="case-01"></a>

## 01 · A · DRE/2008/page_46.pdf-2

> what is the net income per common share in 2007?

Both excerpts missed evidence on a question with multiple marked items. At least one method retained some of those items. Annual report `DRE/2008`, page `page_46.pdf`. Each method kept **13/27** items. FinQA marked **4** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_1` | ✓ 2 | ✓ 1 | Source row 1 · Basic net income available for common shareholders · &#36;56,616 · &#36;217,692 · &#36;145,095 |
| `table_4` | ✓ 8 | ✓ 8 | Source row 4 · Weighted average number of common shares outstanding · 146,915 · 139,255 · 134,883 |
| `text_3` | × 15 | × 17 | unbilled receivables on construction contracts totaled &#36; 22.7 million and &#36; 33.1 million at december 31 , 2008 and 2007 , respectively . |
| `text_5` | × 21 | × 27 | the specific timing of the sale is measured against various criteria in sfas 66 related to the terms of the transactions and any continuing involvement in the form of management or financial assistance from the seller associated with the properties . |

**First row of the original table** [empty] · 2008 · 2007 · 2006

**Last text item before the table** `text_14` the following table reconciles the components of basic and diluted net income per common share ( in thousands ) : .

**Manual audit notes**

- **Required figures or conditions** The question does not specify basic or diluted earnings per share. FinQA uses basic earnings. In 2007, net income available to common shareholders was USD 217,692 thousand (`table_1`), and the weighted average number of common shares was 139,255 thousand (`table_4`). Dividing gives USD 1.56326 per share. The written answer is 1.56.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient to answer.** The top 13 include the formula for basic earnings per share (`text_12`, rank 1), net income (rank 2) and the share count (rank 8). The missing marked items, `text_3` (rank 15) and `text_5` (rank 21), discuss unbilled receivables and the timing of real estate sale recognition, respectively. Neither is needed for the calculation.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient to answer.** MiniLM ranked `table_1` first, `text_12` second and `table_4` eighth. Both table rows identify 2007. The ranks of `text_3` and `text_5` were 17 and 27, respectively.
- **Explanation** Both excerpts preserve the two values and the basis for basic earnings per share. The automatic score counts both excerpts as incomplete because two additional marked sentences are missing.

<details>
<summary>Full page and items retained by each method (27 candidates)</summary>

**TF-IDF top 13 items** `text_12`, `table_1`, `table_3`, `text_14`, `text_13`, `table_0`, `text_18`, `table_4`, `table_2`, `table_7`, `text_16`, `text_15`, `text_2`

**MiniLM top 13 items** `table_1`, `text_12`, `text_14`, `table_3`, `text_13`, `table_7`, `text_15`, `table_4`, `table_2`, `text_18`, `text_16`, `table_6`, `table_5`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | × 18 | × 15 | duke realty corporation annual report , 200844 estimated with reasonable accuracy . |
| `text_1` | × 19 | × 20 | the percentage of completion estimates are based on a comparison of the contract expenditures incurred to the estimated final costs . |
| `text_2` | ✓ 13 | × 23 | changes in job performance , job conditions and estimated profitability may result in revisions to costs and income and are recognized in the period in which the revisions are determined . |
| `text_3` ★ | × 15 | × 17 | unbilled receivables on construction contracts totaled &#36; 22.7 million and &#36; 33.1 million at december 31 , 2008 and 2007 , respectively . |
| `text_4` | × 20 | × 18 | property sales gains on sales of all properties are recognized in accordance with sfas 66 . |
| `text_5` ★ | × 21 | × 27 | the specific timing of the sale is measured against various criteria in sfas 66 related to the terms of the transactions and any continuing involvement in the form of management or financial assistance from the seller associated with the properties . |
| `text_6` | × 22 | × 19 | we make judgments based on the specific terms of each transaction as to the amount of the total profit from the transaction that we recognize considering factors such as continuing ownership interest we may have with the buyer ( 201cpartial sales 201d ) and our level of future involvement with the property or the buyer that acquires the assets . |
| `text_7` | × 23 | × 25 | if the sales criteria are not met , we defer gain recognition and account for the continued operations of the property by applying the finance , installment or cost recovery methods , as appropriate , until the full accrual sales criteria are met . |
| `text_8` | × 24 | × 24 | estimated future costs to be incurred after completion of each sale are included in the determination of the gain on sales . |
| `text_9` | × 25 | × 16 | gains from sales of depreciated property are included in discontinued operations and the proceeds from the sale of these held-for-rental properties are classified in the investing activities section of the consolidated statements of cash flows . |
| `text_10` | × 26 | × 26 | gains or losses from our sale of properties that were developed or repositioned with the intent to sell and not for long-term rental ( 201cbuild-for- sale 201d properties ) are classified as gain on sale of build-for-sale properties in the consolidated statements of operations . |
| `text_11` | × 27 | × 22 | all activities and proceeds received from the development and sale of these buildings are classified in the operating activities section of the consolidated statements of cash flows . |
| `text_12` | ✓ 1 | ✓ 2 | net income per common share basic net income per common share is computed by dividing net income available for common shareholders by the weighted average number of common shares outstanding for the period . |
| `text_13` | ✓ 5 | ✓ 5 | diluted net income per common share is computed by dividing the sum of net income available for common shareholders and the minority interest in earnings allocable to units not owned by us , by the sum of the weighted average number of common shares outstanding and minority units outstanding , including any potential dilutive securities for the period . |
| `text_14` | ✓ 4 | ✓ 3 | the following table reconciles the components of basic and diluted net income per common share ( in thousands ) : . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 | Original column 4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 6 | × 21 | [empty] | 2008 | 2007 | 2006 |
| 1 | `table_1` ★ | ✓ 2 | ✓ 1 | Basic net income available for common shareholders | &#36;56,616 | &#36;217,692 | &#36;145,095 |
| 2 | `table_2` | ✓ 9 | ✓ 9 | Minority interest in earnings of common unitholders | 2,968 | 14,399 | 14,238 |
| 3 | `table_3` | ✓ 3 | ✓ 4 | Diluted net income available for common shareholders | &#36;59,584 | &#36;232,091 | &#36;159,333 |
| 4 | `table_4` ★ | ✓ 8 | ✓ 8 | Weighted average number of common shares outstanding | 146,915 | 139,255 | 134,883 |
| 5 | `table_5` | × 16 | ✓ 13 | Weighted average partnership Units outstanding | 7,619 | 9,204 | 13,186 |
| 6 | `table_6` | × 17 | ✓ 12 | Dilutive shares for stock-based compensation plans (1) | 507 | 1,155 | 1,324 |
| 7 | `table_7` | ✓ 10 | ✓ 6 | Weighted average number of common shares and potential dilutive securities | 155,041 | 149,614 | 149,393 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_15` | ✓ 12 | ✓ 7 | weighted average number of common shares and potential dilutive securities 155041 149614 149393 ( 1 ) excludes ( in thousands of shares ) 7731 , 780 and 719 of anti-dilutive shares for the years ended december 31 , 2008 , 2007 and 2006 , respectively . |
| `text_16` | ✓ 11 | ✓ 11 | also excludes the 3.75% ( 3.75 % ) exchangeable senior notes due november 2011 ( 201cexchangeable notes 201d ) issued in 2006 , that have an anti-dilutive effect on earnings per share for the years ended december 31 , 2008 , 2007 and 2006 . |
| `text_17` | × 14 | × 14 | a joint venture partner in one of our unconsolidated companies has the option to convert a portion of its ownership in the joint venture to our common shares . |
| `text_18` | ✓ 7 | ✓ 10 | the effect of this option on earnings per share was anti-dilutive for the years ended december 31 , 2008 , 2007 and 2006. . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 6 | × 21 | the of 2008 is 2008 ; the of 2007 is 2007 ; the of 2006 is 2006 ; |
| `table_1` ★ | ✓ 2 | ✓ 1 | the basic net income available for common shareholders of 2008 is &#36; 56616 ; the basic net income available for common shareholders of 2007 is &#36; 217692 ; the basic net income available for common shareholders of 2006 is &#36; 145095 ; |
| `table_2` | ✓ 9 | ✓ 9 | the minority interest in earnings of common unitholders of 2008 is 2968 ; the minority interest in earnings of common unitholders of 2007 is 14399 ; the minority interest in earnings of common unitholders of 2006 is 14238 ; |
| `table_3` | ✓ 3 | ✓ 4 | the diluted net income available for common shareholders of 2008 is &#36; 59584 ; the diluted net income available for common shareholders of 2007 is &#36; 232091 ; the diluted net income available for common shareholders of 2006 is &#36; 159333 ; |
| `table_4` ★ | ✓ 8 | ✓ 8 | the weighted average number of common shares outstanding of 2008 is 146915 ; the weighted average number of common shares outstanding of 2007 is 139255 ; the weighted average number of common shares outstanding of 2006 is 134883 ; |
| `table_5` | × 16 | ✓ 13 | the weighted average partnership units outstanding of 2008 is 7619 ; the weighted average partnership units outstanding of 2007 is 9204 ; the weighted average partnership units outstanding of 2006 is 13186 ; |
| `table_6` | × 17 | ✓ 12 | the dilutive shares for stock-based compensation plans ( 1 ) of 2008 is 507 ; the dilutive shares for stock-based compensation plans ( 1 ) of 2007 is 1155 ; the dilutive shares for stock-based compensation plans ( 1 ) of 2006 is 1324 ; |
| `table_7` | ✓ 10 | ✓ 6 | the weighted average number of common shares and potential dilutive securities of 2008 is 155041 ; the weighted average number of common shares and potential dilutive securities of 2007 is 149614 ; the weighted average number of common shares and potential dilutive securities of 2006 is 149393 ; |

</details>

[Back to contents](#contents)

<a id="case-02"></a>

## 02 · A · DRE/2002/page_15.pdf-3

> what was the percent of the total gains that was from the sales of land

Both excerpts missed evidence on a question with multiple marked items. At least one method retained some of those items. Annual report `DRE/2002`, page `page_15.pdf`. Each method kept **16/33** items. FinQA marked **3** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_2` | ✓ 2 | ✓ 1 | Source row 2 · Gain on land sales · 5,080 · 9,165 |
| `table_3` | × 33 | × 30 | Source row 3 · Impairment adjustment · (4,800) · (540) |
| `table_4` | ✓ 3 | × 18 | Source row 4 · Total · &#36;45,708 · &#36;60,692 |

**First row of the original table** [empty] · 2001 · 2000

**Last text item before the table** `text_26` this increase results primarily from the operating result fluctuations in rental and service operations and earnings from sales of real estate assets explained above. .

**Manual audit notes**

- **Required figures or conditions** The question does not specify a year. FinQA uses 2001 gains on sales before impairment. Gains on land were 5,080 and gains on depreciable property were 45,428 in the same units. The share is 5,080 ÷ (5,080 + 45,428) ≈ 10.06%, or 10.1% when rounded. The original program adds the impairment of 4,800 back to the net total of 45,708 to obtain the same denominator of 50,508.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient under FinQA's interpretation.** Adding `table_2` (land, rank 2) and `table_1` (depreciable property, rank 6) gives the gross gains directly. The sentence `text_19` (rank 4) explains both types of gains and the impairment. This calculation does not require the omitted `table_3` (rank 33).
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient under FinQA's interpretation.** MiniLM ranked `table_2` first, `text_19` third and `table_1` fourth. The two gains before impairment can still be added despite the missing total in `table_4` (rank 18) and impairment in `table_3` (rank 30).
- **Explanation** Both excerpts allow the reader to reconstruct the denominator by adding the two types of gains. Using the table's Total directly would give a share based on gains after impairment.

<details>
<summary>Full page and items retained by each method (33 candidates)</summary>

**TF-IDF top 16 items** `text_21`, `table_2`, `table_4`, `text_19`, `text_22`, `table_1`, `text_12`, `text_14`, `text_26`, `text_0`, `text_1`, `text_2`, `text_3`, `text_4`, `text_5`, `text_6`

**MiniLM top 16 items** `table_2`, `text_21`, `text_19`, `table_1`, `text_11`, `text_10`, `text_12`, `text_26`, `text_8`, `text_4`, `text_23`, `text_22`, `text_13`, `text_16`, `text_25`, `text_1`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 10 | × 29 | management 2019s discussion and analysis of financial conditionand results of operations d u k e r e a l t y c o r p o r a t i o n 1 3 2 0 0 2 a n n u a l r e p o r t the &#36; 19.5 million decrease in interest expense is primarily attributable to lower outstanding balances on the company 2019s lines of credit associated with the financing of the company 2019s investment and operating activities . |
| `text_1` | ✓ 11 | ✓ 16 | the company has maintained a significantly lower balance on its lines of credit throughout 2001 compared to 2000 , as a result of its property dispositions proceeds used to fund future development , combined with a lower development level as a result of the slower economy . |
| `text_2` | ✓ 12 | × 21 | additionally , the company paid off &#36; 128.5 million of secured mortgage loans throughout 2001 , as well as an &#36; 85 million unsecured term loan . |
| `text_3` | ✓ 13 | × 26 | these decreases were partially offset by an increase in interest expense on unsecured debt as a result of the company issuing &#36; 175.0 million of debt in february 2001 , as well as a decrease in the amount of interest capitalized in 2001 versus 2000 , because of the decrease in development activity by the company . |
| `text_4` | ✓ 14 | ✓ 10 | as a result of the above-mentioned items , earnings from rental operations increased &#36; 28.9 million from &#36; 225.2 million for the year ended december 31 , 2000 , to &#36; 254.1 million for the year ended december 31 , 2001 . |
| `text_5` | ✓ 15 | × 23 | service operations service operations revenues decreased from &#36; 82.8 million for the year ended december 31 , 2000 , to &#36; 80.5 million for the year ended december 31 , 2001 . |
| `text_6` | ✓ 16 | × 20 | the company experienced a decrease of &#36; 4.3 million in net general contractor revenues from third party jobs because of a decrease in the volume of construction in 2001 , compared to 2000 , as well as slightly lower profit margins . |
| `text_7` | × 17 | × 24 | this decrease is the effect of businesses delaying or terminating plans to expand in the wake of the slowed economy . |
| `text_8` | × 18 | ✓ 9 | property management , maintenance and leasing fee revenues decreased approximately &#36; 2.7 million mainly because of a decrease in landscaping maintenance revenue associated with the sale of the landscape business in the third quarter of 2001 ( see discussion below ) . |
| `text_9` | × 19 | × 22 | construction management and development activity income represents construction and development fees earned on projects where the company acts as the construction manager along with profits from the company 2019s held for sale program whereby the company develops a property for sale upon completion . |
| `text_10` | × 20 | ✓ 6 | the increase in revenues of &#36; 2.2 million in 2001 is primarily because of an increase in profits on the sale of properties from the held for sale program . |
| `text_11` | × 21 | ✓ 5 | other income increased approximately &#36; 2.4 million in 2001 over 2000 ; due to a &#36; 1.8 million gain the company recognized on the sale of its landscape business in the third quarter of 2001 . |
| `text_12` | ✓ 7 | ✓ 7 | the sale of the landscape business resulted in a total net profit of over &#36; 9 million after deducting all related expenses . |
| `text_13` | × 22 | ✓ 13 | this gain will be recognized in varying amounts over the next seven years because the company has an on-going contract to purchase future services from the buyer . |
| `text_14` | ✓ 8 | × 28 | service operations expenses decreased by &#36; 4.7 million for the year ended december 31 , 2001 , compared to the same period in 2000 , as the company reduced total overhead costs throughout 2001 in an effort to minimize the effects of decreased construction and development activity . |
| `text_15` | × 23 | × 17 | the primary savings were experienced in employee salary and related costs through personnel reductions and reduced overhead costs from the sale of the landscaping business . |
| `text_16` | × 24 | ✓ 14 | as a result , earnings from service operations increased from &#36; 32.8 million for the year ended december 31 , 2000 , to &#36; 35.1 million for the year ended december 31 , 2001 . |
| `text_17` | × 25 | × 27 | general and administrative expense general and administrative expense decreased from &#36; 21.1 million in 2000 to &#36; 15.6 million for the year ended december 31 , 2001 , through overhead cost reduction efforts . |
| `text_18` | × 26 | × 32 | in late 2000 and continuing throughout 2001 , the company introduced several cost cutting measures to reduce the amount of overhead , including personnel reductions , centralization of responsibilities and reduction of employee costs such as travel and entertainment . |
| `text_19` | ✓ 4 | ✓ 3 | other income and expenses gain on sale of land and depreciable property dispositions , net of impairment adjustment , was comprised of the following amounts in 2001 and 2000 : gain on sales of depreciable properties represent sales of previously held for investment rental properties . |
| `text_20` | × 27 | × 19 | beginning in 2000 and continuing into 2001 , the company pursued favorable opportunities to dispose of real estate assets that no longer meet long-term investment objectives . |
| `text_21` | ✓ 1 | ✓ 2 | gain on land sales represents sales of undeveloped land owned by the company . |
| `text_22` | ✓ 5 | ✓ 12 | the company pursues opportunities to dispose of land in markets with a high concentration of undeveloped land and those markets where the land no longer meets strategic development plans of the company . |
| `text_23` | × 28 | ✓ 11 | the company recorded a &#36; 4.8 million asset impairment adjustment in 2001 on a single property that was sold in 2002 . |
| `text_24` | × 29 | × 25 | other expense for the year ended december 31 , 2001 , includes a &#36; 1.4 million expense related to an interest rate swap that does not qualify for hedge accounting . |
| `text_25` | × 30 | ✓ 15 | net income available for common shares net income available for common shares for the year ended december 31 , 2001 was &#36; 230.0 million compared to &#36; 213.0 million for the year ended december 31 , 2000 . |
| `text_26` | ✓ 9 | ✓ 8 | this increase results primarily from the operating result fluctuations in rental and service operations and earnings from sales of real estate assets explained above. . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 32 | × 31 | [empty] | 2001 | 2000 |
| 1 | `table_1` | ✓ 6 | ✓ 4 | Gain on sales of depreciable properties | &#36;45,428 | &#36;52,067 |
| 2 | `table_2` ★ | ✓ 2 | ✓ 1 | Gain on land sales | 5,080 | 9,165 |
| 3 | `table_3` ★ | × 33 | × 30 | Impairment adjustment | (4,800) | (540) |
| 4 | `table_4` ★ | ✓ 3 | × 18 | Total | &#36;45,708 | &#36;60,692 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_27` | × 31 | × 33 | . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 32 | × 31 | the of 2001 is 2001 ; the of 2000 is 2000 ; |
| `table_1` | ✓ 6 | ✓ 4 | the gain on sales of depreciable properties of 2001 is &#36; 45428 ; the gain on sales of depreciable properties of 2000 is &#36; 52067 ; |
| `table_2` ★ | ✓ 2 | ✓ 1 | the gain on land sales of 2001 is 5080 ; the gain on land sales of 2000 is 9165 ; |
| `table_3` ★ | × 33 | × 30 | the impairment adjustment of 2001 is -4800 ( 4800 ) ; the impairment adjustment of 2000 is -540 ( 540 ) ; |
| `table_4` ★ | ✓ 3 | × 18 | the total of 2001 is &#36; 45708 ; the total of 2000 is &#36; 60692 ; |

</details>

[Back to contents](#contents)

<a id="case-03"></a>

## 03 · A · GS/2015/page_188.pdf-4

> in billions , what was the total for 2015 and 2014 relating to commitments to invest in funds managed by the firm?

Both excerpts missed evidence on a question with multiple marked items. At least one method retained some of those items. Annual report `GS/2015`, page `page_188.pdf`. Each method kept **20/40** items. FinQA marked **2** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `text_3` | × 27 | × 23 | commitments to investment-grade corporate borrowers are principally used for operating liquidity and general corporate purposes . |
| `text_21` | ✓ 1 | ✓ 1 | of these amounts , &#36; 2.86 billion and &#36; 2.87 billion as of december 2015 and december 2014 , respectively , relate to commitments to invest in funds managed by the firm . |

**First row of the original table** &lt;i&gt;&#36; in millions&lt;/i&gt; · As of December 2015

**Last text item before the table** `text_26` &#36; in millions december 2015 .

**Manual audit notes**

- **Required figures or conditions** Commitments to invest in funds managed by the firm were USD 2.86 billion in December 2015 and USD 2.87 billion in December 2014 (`text_21`). Adding the year-end amounts as requested gives USD 5.73 billion. The sum combines balances at two points in time.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient to answer.** The first item, `text_21`, identifies both amounts, the years and the funds in scope. The second, `text_20`, gives context for investment commitments. The omitted `text_3` (rank 27) discusses the uses of credit by investment-grade corporate borrowers.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient to answer.** MiniLM also placed `text_21` and `text_20` at ranks 1 and 2. At rank 23, `text_3` falls outside the top 20.
- **Explanation** One retained sentence supplies both operands. The other marked sentence, missed by both methods, is unrelated to the addition.

<details>
<summary>Full page and items retained by each method (40 candidates)</summary>

**TF-IDF top 20 items** `text_21`, `text_20`, `table_7`, `text_8`, `text_10`, `text_29`, `text_26`, `table_0`, `text_27`, `text_18`, `text_7`, `text_17`, `text_11`, `text_9`, `text_2`, `text_19`, `text_4`, `table_1`, `table_2`, `table_3`

**MiniLM top 20 items** `text_21`, `text_20`, `text_8`, `text_22`, `table_6`, `text_26`, `table_7`, `table_0`, `table_2`, `table_5`, `table_1`, `table_4`, `table_3`, `text_14`, `text_27`, `text_31`, `text_17`, `text_2`, `text_10`, `text_4`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | × 31 | × 29 | the goldman sachs group , inc . |
| `text_1` | × 32 | × 22 | and subsidiaries notes to consolidated financial statements commercial lending . |
| `text_2` | ✓ 15 | ✓ 18 | the firm 2019s commercial lending commitments are extended to investment-grade and non- investment-grade corporate borrowers . |
| `text_3` ★ | × 27 | × 23 | commitments to investment-grade corporate borrowers are principally used for operating liquidity and general corporate purposes . |
| `text_4` | ✓ 17 | ✓ 20 | the firm also extends lending commitments in connection with contingent acquisition financing and other types of corporate lending as well as commercial real estate financing . |
| `text_5` | × 28 | × 27 | commitments that are extended for contingent acquisition financing are often intended to be short-term in nature , as borrowers often seek to replace them with other funding sources . |
| `text_6` | × 33 | × 28 | sumitomo mitsui financial group , inc . |
| `text_7` | ✓ 11 | × 33 | ( smfg ) provides the firm with credit loss protection on certain approved loan commitments ( primarily investment-grade commercial lending commitments ) . |
| `text_8` | ✓ 4 | ✓ 3 | the notional amount of such loan commitments was &#36; 27.03 billion and &#36; 27.51 billion as of december 2015 and december 2014 , respectively . |
| `text_9` | ✓ 14 | × 32 | the credit loss protection on loan commitments provided by smfg is generally limited to 95% ( 95 % ) of the first loss the firm realizes on such commitments , up to a maximum of approximately &#36; 950 million . |
| `text_10` | ✓ 5 | ✓ 19 | in addition , subject to the satisfaction of certain conditions , upon the firm 2019s request , smfg will provide protection for 70% ( 70 % ) of additional losses on such commitments , up to a maximum of &#36; 1.13 billion , of which &#36; 768 million of protection had been provided as of both december 2015 and december 2014 . |
| `text_11` | ✓ 13 | × 30 | the firm also uses other financial instruments to mitigate credit risks related to certain commitments not covered by smfg . |
| `text_12` | × 34 | × 38 | these instruments primarily include credit default swaps that reference the same or similar underlying instrument or entity , or credit default swaps that reference a market index . |
| `text_13` | × 35 | × 24 | warehouse financing . |
| `text_14` | × 24 | ✓ 14 | the firm provides financing to clients who warehouse financial assets . |
| `text_15` | × 36 | × 25 | these arrangements are secured by the warehoused assets , primarily consisting of consumer and corporate loans . |
| `text_16` | × 30 | × 26 | contingent and forward starting resale and securities borrowing agreements/forward starting repurchase and secured lending agreements the firm enters into resale and securities borrowing agreements and repurchase and secured lending agreements that settle at a future date , generally within three business days . |
| `text_17` | ✓ 12 | ✓ 17 | the firm also enters into commitments to provide contingent financing to its clients and counterparties through resale agreements . |
| `text_18` | ✓ 10 | × 21 | the firm 2019s funding of these commitments depends on the satisfaction of all contractual conditions to the resale agreement and these commitments can expire unused . |
| `text_19` | ✓ 16 | × 34 | letters of credit the firm has commitments under letters of credit issued by various banks which the firm provides to counterparties in lieu of securities or cash to satisfy various collateral and margin deposit requirements . |
| `text_20` | ✓ 2 | ✓ 2 | investment commitments the firm 2019s investment commitments of &#36; 6.05 billion and &#36; 5.16 billion as of december 2015 and december 2014 , respectively , include commitments to invest in private equity , real estate and other assets directly and through funds that the firm raises and manages . |
| `text_21` ★ | ✓ 1 | ✓ 1 | of these amounts , &#36; 2.86 billion and &#36; 2.87 billion as of december 2015 and december 2014 , respectively , relate to commitments to invest in funds managed by the firm . |
| `text_22` | × 26 | ✓ 4 | if these commitments are called , they would be funded at market value on the date of investment . |
| `text_23` | × 29 | × 37 | leases the firm has contractual obligations under long-term noncancelable lease agreements for office space expiring on various dates through 2069 . |
| `text_24` | × 37 | × 36 | certain agreements are subject to periodic escalation provisions for increases in real estate taxes and other charges . |
| `text_25` | × 38 | × 35 | the table below presents future minimum rental payments , net of minimum sublease rentals . |
| `text_26` | ✓ 7 | ✓ 6 | &#36; in millions december 2015 . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 |
| --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 8 | ✓ 8 | &lt;i&gt;&#36; in millions&lt;/i&gt; | As of December 2015 |
| 1 | `table_1` | ✓ 18 | ✓ 11 | 2016 | &#36; 317 |
| 2 | `table_2` | ✓ 19 | ✓ 9 | 2017 | 313 |
| 3 | `table_3` | ✓ 20 | ✓ 13 | 2018 | 301 |
| 4 | `table_4` | × 21 | ✓ 12 | 2019 | 258 |
| 5 | `table_5` | × 22 | ✓ 10 | 2020 | 226 |
| 6 | `table_6` | × 23 | ✓ 5 | 2021 - thereafter | 1,160 |
| 7 | `table_7` | ✓ 3 | ✓ 7 | Total | &#36;2,575 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_27` | ✓ 9 | ✓ 15 | rent charged to operating expense was &#36; 249 million for 2015 , &#36; 309 million for 2014 and &#36; 324 million for 2013 . |
| `text_28` | × 39 | × 40 | operating leases include office space held in excess of current requirements . |
| `text_29` | ✓ 6 | × 31 | rent expense relating to space held for growth is included in 201coccupancy . 201d the firm records a liability , based on the fair value of the remaining lease rentals reduced by any potential or existing sublease rentals , for leases where the firm has ceased using the space and management has concluded that the firm will not derive any future economic benefits . |
| `text_30` | × 40 | × 39 | costs to terminate a lease before the end of its term are recognized and measured at fair value on termination . |
| `text_31` | × 25 | ✓ 16 | 176 goldman sachs 2015 form 10-k . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 8 | ✓ 8 | &#36; in millions the &#36; in millions of as of december 2015 is as of december 2015 ; |
| `table_1` | ✓ 18 | ✓ 11 | &#36; in millions the 2016 of as of december 2015 is &#36; 317 ; |
| `table_2` | ✓ 19 | ✓ 9 | &#36; in millions the 2017 of as of december 2015 is 313 ; |
| `table_3` | ✓ 20 | ✓ 13 | &#36; in millions the 2018 of as of december 2015 is 301 ; |
| `table_4` | × 21 | ✓ 12 | &#36; in millions the 2019 of as of december 2015 is 258 ; |
| `table_5` | × 22 | ✓ 10 | &#36; in millions the 2020 of as of december 2015 is 226 ; |
| `table_6` | × 23 | ✓ 5 | &#36; in millions the 2021 - thereafter of as of december 2015 is 1160 ; |
| `table_7` | ✓ 3 | ✓ 7 | &#36; in millions the total of as of december 2015 is &#36; 2575 ; |

</details>

[Back to contents](#contents)

<a id="case-04"></a>

## 04 · A · AON/2007/page_175.pdf-1

> what is the net change in aon 2019s unpaid restructuring liabilities during 2007?

Both excerpts missed evidence on a question with multiple marked items. At least one method retained some of those items. Annual report `AON/2007`, page `page_175.pdf`. Each method kept **8/17** items. FinQA marked **3** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_9` | ✓ 4 | ✓ 3 | Source row 9 · Expensed in 2007 · 38 |
| `table_10` | ✓ 6 | × 13 | Source row 10 · Cash payments in 2007 · (110) |
| `table_11` | × 17 | × 15 | Source row 11 · Foreign currency revaluation · 1 |

**First row of the original table** Balance at January 1, 2005 · &#36;—

**Last text item before the table** `text_1` ( millions ) .

**Manual audit notes**

- **Required figures or conditions** In 2007, the liability for the 2005 restructuring plan changed by −71 million USD. The components in millions of USD were expenses recognized (+38), cash payments (−110) and currency revaluation (+1), in `table_9` through `table_11`. Subtracting the 2006 closing balance of 134 from the 2007 closing balance of 63 (`table_8` and `table_12`) gives the same change.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Partial answer only.** The top 8 include +38 (rank 4), −110 (rank 6) and the closing balance of 63 (rank 5). They omit the currency revaluation of +1 (`table_11`, rank 17) and the opening balance of 134 (`table_8`, rank 16). The sum of the first two changes, −72, captures only part of the movement.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Partial answer only.** The top 8 include +38 (rank 3) and the closing balance of 63 (rank 7). The 2007 cash payments and currency revaluation rank 13 and 15, and the opening balance ranks 10. The retained 2005 closing balance and 2006 expenses do not establish the 2006 closing balance.
- **Explanation** Neither excerpt contains all changes for the year or the opening balance needed to calculate the change from the closing balance.

<details>
<summary>Full page and items retained by each method (17 candidates)</summary>

**TF-IDF top 8 items** `text_2`, `text_3`, `text_0`, `table_9`, `table_12`, `table_10`, `text_1`, `table_0`

**MiniLM top 8 items** `text_2`, `text_0`, `table_9`, `table_1`, `table_5`, `text_3`, `table_12`, `table_4`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 3 | ✓ 2 | notes to consolidated financial statements the following table sets forth the activity related to the 2005 restructuring plan liabilities . |
| `text_1` | ✓ 7 | × 17 | ( millions ) . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 |
| --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 8 | × 9 | Balance at January 1, 2005 | &#36;— |
| 1 | `table_1` | × 9 | ✓ 4 | Expensed in 2005 | 141 |
| 2 | `table_2` | × 10 | × 11 | Cash payments in 2005 | (23) |
| 3 | `table_3` | × 11 | × 16 | Foreign currency revaluation | (2) |
| 4 | `table_4` | × 12 | ✓ 8 | Balance at December 31, 2005 | 116 |
| 5 | `table_5` | × 13 | ✓ 5 | Expensed in 2006 | 155 |
| 6 | `table_6` | × 14 | × 12 | Cash payments in 2006 | (141) |
| 7 | `table_7` | × 15 | × 14 | Foreign currency revaluation | 4 |
| 8 | `table_8` | × 16 | × 10 | Balance at December 31, 2006 | 134 |
| 9 | `table_9` ★ | ✓ 4 | ✓ 3 | Expensed in 2007 | 38 |
| 10 | `table_10` ★ | ✓ 6 | × 13 | Cash payments in 2007 | (110) |
| 11 | `table_11` ★ | × 17 | × 15 | Foreign currency revaluation | 1 |
| 12 | `table_12` | ✓ 5 | ✓ 7 | Balance at December 31, 2007 | &#36;63 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_2` | ✓ 1 | ✓ 1 | aon 2019s unpaid restructuring liabilities are included in both accounts payable and accrued liabilities and other non-current liabilities in the consolidated statements of financial position . |
| `text_3` | ✓ 2 | ✓ 6 | aon corporation . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 8 | × 9 | balance at january 1 2005 the balance at january 1 2005 of &#36; 2014 is &#36; 2014 ; |
| `table_1` | × 9 | ✓ 4 | balance at january 1 2005 the expensed in 2005 of &#36; 2014 is 141 ; |
| `table_2` | × 10 | × 11 | balance at january 1 2005 the cash payments in 2005 of &#36; 2014 is -23 ( 23 ) ; |
| `table_3` | × 11 | × 16 | balance at january 1 2005 the foreign currency revaluation of &#36; 2014 is -2 ( 2 ) ; |
| `table_4` | × 12 | ✓ 8 | balance at january 1 2005 the balance at december 31 2005 of &#36; 2014 is 116 ; |
| `table_5` | × 13 | ✓ 5 | balance at january 1 2005 the expensed in 2006 of &#36; 2014 is 155 ; |
| `table_6` | × 14 | × 12 | balance at january 1 2005 the cash payments in 2006 of &#36; 2014 is -141 ( 141 ) ; |
| `table_7` | × 15 | × 14 | balance at january 1 2005 the foreign currency revaluation of &#36; 2014 is 4 ; |
| `table_8` | × 16 | × 10 | balance at january 1 2005 the balance at december 31 2006 of &#36; 2014 is 134 ; |
| `table_9` ★ | ✓ 4 | ✓ 3 | balance at january 1 2005 the expensed in 2007 of &#36; 2014 is 38 ; |
| `table_10` ★ | ✓ 6 | × 13 | balance at january 1 2005 the cash payments in 2007 of &#36; 2014 is -110 ( 110 ) ; |
| `table_11` ★ | × 17 | × 15 | balance at january 1 2005 the foreign currency revaluation of &#36; 2014 is 1 ; |
| `table_12` | ✓ 5 | ✓ 7 | balance at january 1 2005 the balance at december 31 2007 of &#36; 2014 is &#36; 63 ; |

</details>

[Back to contents](#contents)

<a id="case-05"></a>

## 05 · A · DISCA/2011/page_49.pdf-4

> did the b series stock outperform the a series based on 5 year total return?

Both excerpts missed evidence on a question with multiple marked items. At least one method retained some of those items. Annual report `DISCA/2011`, page `page_49.pdf`. Each method kept **8/16** items. FinQA marked **2** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_1` | × 12 | × 9 | Source row 1 · DISCA · &#36;102.53 · &#36;222.09 · &#36;301.96 · &#36;296.67 |
| `table_2` | × 13 | ✓ 6 | Source row 2 · DISCB · &#36;78.53 · &#36;162.82 · &#36;225.95 · &#36;217.56 |

**First row of the original table** [empty] · December 31, 2008 · December 31, 2009 · December 31, 2010 · December 31, 2011

**Last text item before the table** `text_8` december 31 , december 31 , december 31 , december 31 .

**Manual audit notes**

- **Required figures or conditions** The question refers to five years. According to `text_2`, the comparison runs from 2008-09-18 to 2011-12-31 and assumes an investment of USD 100 in each stock with dividends reinvested. The ending values were USD 296.67 for A and USD 217.56 for B (`table_1` and `table_2`). B did not outperform A over that period, consistent with the written answer “no.” The page does not establish returns over a full five years.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Insufficient to compare the two stocks.** The top 8 include the starting date and period in `text_2` (rank 3). The rows for A and B rank 12 and 13. The retained discussion of repurchases gives neither ending investment value.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Partial answer only.** MiniLM retained the comparison assumptions in `text_2` (rank 4) and the row for B (rank 6). The row for A ranks 9, just outside the budget. Neither the Series C row nor the S&P 500 row supplies the return for A.
- **Explanation** For the documented period, TF-IDF missed both ending values and MiniLM missed only A. Even the full page is insufficient for the literal five-year comparison.

<details>
<summary>Full page and items retained by each method (16 candidates)</summary>

**TF-IDF top 8 items** `text_0`, `text_7`, `text_2`, `text_1`, `text_4`, `text_3`, `text_5`, `text_6`

**MiniLM top 8 items** `text_0`, `text_7`, `text_1`, `text_2`, `table_4`, `table_2`, `text_6`, `table_3`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 1 | ✓ 1 | stock performance graph the following graph sets forth the cumulative total shareholder return on our series a common stock , series b common stock and series c common stock as compared with the cumulative total return of the companies listed in the standard and poor 2019s 500 stock index ( 201cs&amp;p 500 index 201d ) and a peer group of companies comprised of cbs corporation class b common stock , news corporation class a common stock , scripps network interactive , inc. , time warner , inc. , viacom , inc . |
| `text_1` | ✓ 4 | ✓ 3 | class b common stock and the walt disney company . |
| `text_2` | ✓ 3 | ✓ 4 | the graph assumes &#36; 100 originally invested on september 18 , 2008 , the date upon which our common stock began trading , in each of our series a common stock , series b common stock and series c common stock , the s&amp;p 500 index , and the stock of our peer group companies , including reinvestment of dividends , for the period september 18 , 2008 through december 31 , 2008 and the years ended december 31 , 2009 , 2010 and 2011 . |
| `text_3` | ✓ 6 | × 14 | of cash on hand , cash generated by operations , borrowings under our revolving credit facility and future financing transactions . |
| `text_4` | ✓ 5 | × 12 | under the program , management is authorized to purchase shares from time to time through open market purchases or privately negotiated transactions at prevailing prices as permitted by securities laws and other legal requirements , and subject to stock price , business conditions , market conditions and other factors . |
| `text_5` | ✓ 7 | × 11 | the repurchase program does not have an expiration date . |
| `text_6` | ✓ 8 | ✓ 7 | the above repurchases were funded using cash on hand . |
| `text_7` | ✓ 2 | ✓ 2 | there were no repurchases of our series a common stock or series b common stock during the three months ended december 31 , 2011 . |
| `text_8` | × 9 | × 15 | december 31 , december 31 , december 31 , december 31 . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 | Original column 4 | Original column 5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 11 | × 13 | [empty] | December 31, 2008 | December 31, 2009 | December 31, 2010 | December 31, 2011 |
| 1 | `table_1` ★ | × 12 | × 9 | DISCA | &#36;102.53 | &#36;222.09 | &#36;301.96 | &#36;296.67 |
| 2 | `table_2` ★ | × 13 | ✓ 6 | DISCB | &#36;78.53 | &#36;162.82 | &#36;225.95 | &#36;217.56 |
| 3 | `table_3` | × 14 | ✓ 8 | DISCK | &#36;83.69 | &#36;165.75 | &#36;229.31 | &#36;235.63 |
| 4 | `table_4` | × 15 | ✓ 5 | S&amp;P 500 | &#36;74.86 | &#36;92.42 | &#36;104.24 | &#36;104.23 |
| 5 | `table_5` | × 16 | × 10 | Peer Group | &#36;68.79 | &#36;100.70 | &#36;121.35 | &#36;138.19 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_9` | × 10 | × 16 | . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 11 | × 13 | the of december 31 2008 is december 31 2008 ; the of december 31 2009 is december 31 2009 ; the of december 31 2010 is december 31 2010 ; the of december 31 2011 is december 31 2011 ; |
| `table_1` ★ | × 12 | × 9 | the disca of december 31 2008 is &#36; 102.53 ; the disca of december 31 2009 is &#36; 222.09 ; the disca of december 31 2010 is &#36; 301.96 ; the disca of december 31 2011 is &#36; 296.67 ; |
| `table_2` ★ | × 13 | ✓ 6 | the discb of december 31 2008 is &#36; 78.53 ; the discb of december 31 2009 is &#36; 162.82 ; the discb of december 31 2010 is &#36; 225.95 ; the discb of december 31 2011 is &#36; 217.56 ; |
| `table_3` | × 14 | ✓ 8 | the disck of december 31 2008 is &#36; 83.69 ; the disck of december 31 2009 is &#36; 165.75 ; the disck of december 31 2010 is &#36; 229.31 ; the disck of december 31 2011 is &#36; 235.63 ; |
| `table_4` | × 15 | ✓ 5 | the s&amp;p 500 of december 31 2008 is &#36; 74.86 ; the s&amp;p 500 of december 31 2009 is &#36; 92.42 ; the s&amp;p 500 of december 31 2010 is &#36; 104.24 ; the s&amp;p 500 of december 31 2011 is &#36; 104.23 ; |
| `table_5` | × 16 | × 10 | the peer group of december 31 2008 is &#36; 68.79 ; the peer group of december 31 2009 is &#36; 100.70 ; the peer group of december 31 2010 is &#36; 121.35 ; the peer group of december 31 2011 is &#36; 138.19 ; |

</details>

[Back to contents](#contents)

<a id="case-06"></a>

## 06 · A · HUM/2017/page_118.pdf-3

> in 2017 what was the percent of the total amortization expense that was due in 2019

Both excerpts missed evidence on a question with multiple marked items. At least one method retained some of those items. Annual report `HUM/2017`, page `page_118.pdf`. Each method kept **5/11** items. FinQA marked **5** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_2` | × 8 | ✓ 4 | Source row 2 · 2018 · &#36;64 |
| `table_3` | ✓ 1 | × 6 | Source row 3 · 2019 · 54 |
| `table_4` | × 9 | × 7 | Source row 4 · 2020 · 52 |
| `table_5` | × 10 | ✓ 3 | Source row 5 · 2021 · 19 |
| `table_6` | × 11 | × 8 | Source row 6 · 2022 · 16 |

**First row of the original table** [empty] · (in millions)

**Last text item before the table** `text_2` the following table presents our estimate of amortization expense for each of the five next succeeding fiscal years: .

**Manual audit notes**

- **Required figures or conditions** The sentence `text_2` identifies these as estimates for the next five fiscal years. As of 2017, projected amortization for 2018–2022 was USD 64, 54, 52, 19 and 16 million, respectively (`table_2` through `table_6`). The total was 205 million, giving a 2019 share of 54 ÷ 205 ≈ 26.3%.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Partial answer only.** The top 5 include the 2019 amount of 54 (`table_3`, rank 1). The amounts for the other four years rank 8–11, so the denominator cannot be reconstructed.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Partial answer only.** MiniLM retained 64 for 2018 and 19 for 2021 (`table_2` at rank 4 and `table_5` at rank 3). The 2019 numerator ranks 6. The amounts for 2020 and 2022 also fall outside the budget.
- **Explanation** Neither excerpt establishes the five-year total. Both retain `text_1`, which gives actual amortization of USD 75 million in 2017. That figure cannot serve as the denominator for the following five years.

<details>
<summary>Full page and items retained by each method (11 candidates)</summary>

**TF-IDF top 5 items** `table_3`, `text_1`, `text_2`, `text_0`, `text_3`

**MiniLM top 5 items** `text_1`, `text_2`, `table_5`, `table_2`, `table_1`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 4 | × 10 | humana inc . |
| `text_1` | ✓ 2 | ✓ 1 | notes to consolidated financial statements 2014 ( continued ) amortization expense for other intangible assets was approximately &#36; 75 million in 2017 , &#36; 77 million in 2016 , and &#36; 93 million in 2015 . |
| `text_2` | ✓ 3 | ✓ 2 | the following table presents our estimate of amortization expense for each of the five next succeeding fiscal years: . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 |
| --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 6 | × 9 | [empty] | (in millions) |
| 1 | `table_1` | × 7 | ✓ 5 | For the years ending December 31, | [empty] |
| 2 | `table_2` ★ | × 8 | ✓ 4 | 2018 | &#36;64 |
| 3 | `table_3` ★ | ✓ 1 | × 6 | 2019 | 54 |
| 4 | `table_4` ★ | × 9 | × 7 | 2020 | 52 |
| 5 | `table_5` ★ | × 10 | ✓ 3 | 2021 | 19 |
| 6 | `table_6` ★ | × 11 | × 8 | 2022 | 16 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_3` | ✓ 5 | × 11 | . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 6 | × 9 | the of ( in millions ) is ( in millions ) ; |
| `table_1` | × 7 | ✓ 5 | the for the years ending december 31, of ( in millions ) is ; |
| `table_2` ★ | × 8 | ✓ 4 | the 2018 of ( in millions ) is &#36; 64 ; |
| `table_3` ★ | ✓ 1 | × 6 | the 2019 of ( in millions ) is 54 ; |
| `table_4` ★ | × 9 | × 7 | the 2020 of ( in millions ) is 52 ; |
| `table_5` ★ | × 10 | ✓ 3 | the 2021 of ( in millions ) is 19 ; |
| `table_6` ★ | × 11 | × 8 | the 2022 of ( in millions ) is 16 ; |

</details>

[Back to contents](#contents)

<a id="case-07"></a>

## 07 · A · STT/2006/page_95.pdf-2

> in 2006 , what percent of unrealized loss did foreign currency translation offset?

Both excerpts missed evidence on a question with multiple marked items. At least one method retained some of those items. Annual report `STT/2006`, page `page_95.pdf`. Each method kept **17/35** items. FinQA marked **3** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_1` | ✓ 1 | ✓ 1 | Source row 1 · Foreign currency translation · &#36;197 · &#36;73 · &#36;213 |
| `table_3` | ✓ 4 | ✓ 2 | Source row 3 · Unrealized loss on available-for-sale securities · (227) · (285) · (56) |
| `text_8` | × 26 | × 28 | we are not the primary beneficiary of these cdos , as defined by fin 46 ( r ) , and do not record these cdos in our consolidated financial statements . |

**First row of the original table** (In millions) · 2006 · 2005 · 2004

**Last text item before the table** `text_22` accumulated other comprehensive ( loss ) income: .

**Manual audit notes**

- **Required figures or conditions** FinQA's program uses a 2006 foreign currency translation gain of USD 197 million (`table_1`) and the absolute value of the unrealized loss on available-for-sale securities, USD 227 million (`table_3`). The ratio is 197 ÷ 227 ≈ 86.78%. The question specifies only an “unrealized loss.” The table also lists hedging losses, so the choice of denominator matters.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient under FinQA's interpretation.** The top 17 include `table_1` (rank 1) and `table_3` (rank 4), both with year and units. The missing marked item `text_8` ranks 26.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient under FinQA's interpretation.** The two rows with the required values rank 1 and 2. The omission of `text_8` (rank 28) does not prevent the calculation.
- **Explanation** Both methods missed a marked sentence about whether to consolidate CDOs in the financial statements. It supplies no additional information about the numerator, denominator or year used by the annotators.

<details>
<summary>Full page and items retained by each method (35 candidates)</summary>

**TF-IDF top 17 items** `table_1`, `table_5`, `text_12`, `table_3`, `table_2`, `text_22`, `text_24`, `table_0`, `text_16`, `text_19`, `text_9`, `text_23`, `table_6`, `text_1`, `text_14`, `text_21`, `table_4`

**MiniLM top 17 items** `table_1`, `table_3`, `table_5`, `table_2`, `text_24`, `table_6`, `text_1`, `text_11`, `text_22`, `text_23`, `text_6`, `text_9`, `text_21`, `table_0`, `text_0`, `text_2`, `text_10`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | × 19 | ✓ 15 | defined by fin 46 ( r ) , as a result of the issuance of subordinated notes by the conduits to third-party investors , and we do not record these conduits in our consolidated financial statements . |
| `text_1` | ✓ 14 | ✓ 7 | at december 31 , 2006 and 2005 , total assets in unconsolidated conduits were &#36; 25.25 billion and &#36; 17.90 billion , respectively . |
| `text_2` | × 20 | ✓ 16 | our off-balance sheet commitments to these conduits are disclosed in note 10 . |
| `text_3` | × 21 | × 34 | collateralized debt obligations : we manage a series of collateralized debt obligations , or 201ccdos . 201d a cdo is a managed investment vehicle which purchases a portfolio of diversified highly-rated assets . |
| `text_4` | × 22 | × 25 | a cdo funds purchases through the issuance of several tranches of debt and equity , the repayment and return of which are linked to the performance of the assets in the cdo . |
| `text_5` | × 23 | × 27 | typically , our involvement is as collateral manager . |
| `text_6` | × 24 | ✓ 11 | we may also invest in a small percentage of the debt issued . |
| `text_7` | × 25 | × 24 | these entities typically meet the definition of a variable interest entity as defined by fin 46 ( r ) . |
| `text_8` ★ | × 26 | × 28 | we are not the primary beneficiary of these cdos , as defined by fin 46 ( r ) , and do not record these cdos in our consolidated financial statements . |
| `text_9` | ✓ 11 | ✓ 12 | at december 31 , 2006 and 2005 , total assets in these cdos were &#36; 3.48 billion and &#36; 2.73 billion , respectively . |
| `text_10` | × 27 | ✓ 17 | during 2005 , we acquired and transferred &#36; 60 million of investment securities from our available-for- sale portfolio into a cdo . |
| `text_11` | × 28 | ✓ 8 | this transfer , which was executed at fair market value in exchange for cash , was treated as a sale . |
| `text_12` | ✓ 3 | × 21 | we did not acquire or transfer any investment securities to a cdo during 2006 . |
| `text_13` | × 29 | × 26 | note 12 . |
| `text_14` | ✓ 15 | × 30 | shareholders 2019 equity treasury stock : during the first quarter of 2006 , we purchased 3 million shares of our common stock under a program authorized by our board of directors , or 201cboard , 201d in 2005 . |
| `text_15` | × 18 | × 32 | on march 16 , 2006 , the board authorized a new program for the purchase of up to 15 million shares of our common stock for general corporate purposes , including mitigating the dilutive impact of shares issued under employee benefit programs , and terminated the 2005 program . |
| `text_16` | ✓ 9 | × 23 | under this new program , we purchased 2.8 million shares of our common stock during 2006 , and as of december 31 , 2006 , 12.2 million shares were available for purchase . |
| `text_17` | × 30 | × 33 | we utilize third-party broker-dealers to acquire common shares on the open market in the execution of our stock purchase program . |
| `text_18` | × 31 | × 35 | in addition , shares may be acquired for other deferred compensation plans , held by an external trustee , that are not part of the common stock purchase program . |
| `text_19` | ✓ 10 | × 20 | as of december 31 , 2006 , on a cumulative basis , approximately 395000 shares have been purchased and are held in trust . |
| `text_20` | × 32 | × 19 | these shares are recorded as treasury stock in our consolidated statement of condition . |
| `text_21` | ✓ 16 | ✓ 13 | during 2006 , 2005 and 2004 , we purchased and recorded as treasury stock a total of 5.8 million shares , 13.1 million shares and 4.1 million shares , respectively , at an average historical cost per share of &#36; 63 , &#36; 51 and &#36; 43 , respectively . |
| `text_22` | ✓ 6 | ✓ 9 | accumulated other comprehensive ( loss ) income: . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 | Original column 4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 8 | ✓ 14 | (In millions) | 2006 | 2005 | 2004 |
| 1 | `table_1` ★ | ✓ 1 | ✓ 1 | Foreign currency translation | &#36;197 | &#36;73 | &#36;213 |
| 2 | `table_2` | ✓ 5 | ✓ 4 | Unrealized gain (loss) on hedges of net investments in non-U.S. subsidiaries | (7) | 11 | (26) |
| 3 | `table_3` ★ | ✓ 4 | ✓ 2 | Unrealized loss on available-for-sale securities | (227) | (285) | (56) |
| 4 | `table_4` | ✓ 17 | × 18 | Minimum pension liability | (186) | (26) | (26) |
| 5 | `table_5` | ✓ 2 | ✓ 3 | Unrealized loss on cash flow hedges | (1) | (4) | (13) |
| 6 | `table_6` | ✓ 13 | ✓ 6 | Total | &#36;(224) | &#36;(231) | &#36;92 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_23` | ✓ 12 | ✓ 10 | for the year ended december 31 , 2006 , we realized net gains of &#36; 15 million on sales of available-for- sale securities . |
| `text_24` | ✓ 7 | ✓ 5 | unrealized losses of &#36; 7 million were included in other comprehensive income at december 31 , 2005 , net of deferred taxes of &#36; 4 million , related to these sales . |
| `text_25` | × 33 | × 22 | seq 86 copyarea : 38 . |
| `text_26` | × 34 | × 31 | x 54 . |
| `text_27` | × 35 | × 29 | trimsize : 8.25 x 10.75 typeset state street corporation serverprocess c:&#92;&#92;fc&#92;&#92;delivery&#95;1024177&#92;&#92;2771-1-dm&#95;p.pdf chksum : 0 cycle 1merrill corporation 07-2771-1 thu mar 01 17:10:46 2007 ( v 2.247w--stp1pae18 ) . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 8 | ✓ 14 | ( in millions ) the ( in millions ) of 2006 is 2006 ; the ( in millions ) of 2005 is 2005 ; the ( in millions ) of 2004 is 2004 ; |
| `table_1` ★ | ✓ 1 | ✓ 1 | ( in millions ) the foreign currency translation of 2006 is &#36; 197 ; the foreign currency translation of 2005 is &#36; 73 ; the foreign currency translation of 2004 is &#36; 213 ; |
| `table_2` | ✓ 5 | ✓ 4 | ( in millions ) the unrealized gain ( loss ) on hedges of net investments in non-u.s . subsidiaries of 2006 is -7 ( 7 ) ; the unrealized gain ( loss ) on hedges of net investments in non-u.s . subsidiaries of 2005 is 11 ; the unrealized gain ( loss ) on hedges of net investments in non-u.s . subsidiaries of 2004 is -26 ( 26 ) ; |
| `table_3` ★ | ✓ 4 | ✓ 2 | ( in millions ) the unrealized loss on available-for-sale securities of 2006 is -227 ( 227 ) ; the unrealized loss on available-for-sale securities of 2005 is -285 ( 285 ) ; the unrealized loss on available-for-sale securities of 2004 is -56 ( 56 ) ; |
| `table_4` | ✓ 17 | × 18 | ( in millions ) the minimum pension liability of 2006 is -186 ( 186 ) ; the minimum pension liability of 2005 is -26 ( 26 ) ; the minimum pension liability of 2004 is -26 ( 26 ) ; |
| `table_5` | ✓ 2 | ✓ 3 | ( in millions ) the unrealized loss on cash flow hedges of 2006 is -1 ( 1 ) ; the unrealized loss on cash flow hedges of 2005 is -4 ( 4 ) ; the unrealized loss on cash flow hedges of 2004 is -13 ( 13 ) ; |
| `table_6` | ✓ 13 | ✓ 6 | ( in millions ) the total of 2006 is &#36; -224 ( 224 ) ; the total of 2005 is &#36; -231 ( 231 ) ; the total of 2004 is &#36; 92 ; |

</details>

[Back to contents](#contents)

<a id="case-08"></a>

## 08 · A · PNC/2012/page_68.pdf-1

> by what percentage did total residential mortgages increase from 2011 to 2012?

Both excerpts missed evidence on a question with multiple marked items. At least one method retained some of those items. Annual report `PNC/2012`, page `page_68.pdf`. Each method kept **18/37** items. FinQA marked **2** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_6` | ✓ 1 | ✓ 3 | Source row 6 · Total residential mortgages · 2,220 · 1,522 |
| `text_22` | × 32 | × 21 | loans held for sale table 15 : loans held for sale in millions december 31 december 31 . |

**First row of the original table** In millions · December 312012 · December 312011

**Last text item before the table** `text_22` ★ loans held for sale table 15 : loans held for sale in millions december 31 december 31 .

**Manual audit notes**

- **Required figures or conditions** In the loans held for sale table, total residential mortgage loans rose from USD 1,522 million at year-end 2011 to USD 2,220 million at year-end 2012 (`table_6`). Using 2011 as the base gives (2,220 − 1,522) ÷ 1,522 ≈ 45.9%.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient to calculate the answer.** The total in `table_6` ranks 1. The row identifies the units and the year for each amount. The table title in `text_22` (rank 32) is missing. Both residential loan components, `table_4` and `table_5`, fall within the top 18 and can be added by year to confirm the totals.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient to calculate the answer.** The total in `table_6` ranks 3. MiniLM also retained `table_4` (rank 6) and `table_5` (rank 1). The title in `text_22` ranks 21, outside the top 18.
- **Explanation** Both methods missed the title identifying the table as loans held for sale. Each retained the residential loan total named in the question, both dates and the corresponding amounts, enough to calculate the increase independently.

<details>
<summary>Full page and items retained by each method (37 candidates)</summary>

**TF-IDF top 18 items** `table_6`, `table_3`, `table_8`, `table_4`, `text_2`, `text_24`, `table_5`, `text_1`, `text_25`, `table_1`, `text_5`, `text_21`, `text_0`, `table_2`, `text_12`, `text_7`, `text_9`, `text_15`

**MiniLM top 18 items** `table_5`, `text_0`, `table_6`, `table_2`, `table_3`, `table_4`, `text_10`, `table_1`, `text_25`, `text_9`, `text_24`, `text_5`, `text_3`, `text_2`, `text_16`, `text_23`, `text_12`, `text_1`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 13 | ✓ 2 | residential mortgage-backed securities at december 31 , 2012 , our residential mortgage-backed securities portfolio was comprised of &#36; 31.4 billion fair value of us government agency-backed securities and &#36; 6.1 billion fair value of non-agency ( private issuer ) securities . |
| `text_1` | ✓ 8 | ✓ 18 | the agency securities are generally collateralized by 1-4 family , conforming , fixed-rate residential mortgages . |
| `text_2` | ✓ 5 | ✓ 14 | the non-agency securities are also generally collateralized by 1-4 family residential mortgages . |
| `text_3` | × 25 | ✓ 13 | the mortgage loans underlying the non-agency securities are generally non-conforming ( i.e. , original balances in excess of the amount qualifying for agency securities ) and predominately have interest rates that are fixed for a period of time , after which the rate adjusts to a floating rate based upon a contractual spread that is indexed to a market rate ( i.e. , a 201chybrid arm 201d ) , or interest rates that are fixed for the term of the loan . |
| `text_4` | × 26 | × 25 | substantially all of the non-agency securities are senior tranches in the securitization structure and at origination had credit protection in the form of credit enhancement , over- collateralization and/or excess spread accounts . |
| `text_5` | ✓ 11 | ✓ 12 | during 2012 , we recorded otti credit losses of &#36; 99 million on non-agency residential mortgage-backed securities . |
| `text_6` | × 27 | × 31 | all of the losses were associated with securities rated below investment grade . |
| `text_7` | ✓ 16 | × 20 | as of december 31 , 2012 , the noncredit portion of impairment recorded in accumulated other comprehensive income for non-agency residential mortgage- backed securities for which we have recorded an otti credit loss totaled &#36; 150 million and the related securities had a fair value of &#36; 3.7 billion . |
| `text_8` | × 22 | × 26 | the fair value of sub-investment grade investment securities for which we have not recorded an otti credit loss as of december 31 , 2012 totaled &#36; 1.9 billion , with unrealized net gains of &#36; 114 million . |
| `text_9` | ✓ 17 | ✓ 10 | commercial mortgage-backed securities the fair value of the non-agency commercial mortgage- backed securities portfolio was &#36; 5.9 billion at december 31 , 2012 and consisted of fixed-rate , private-issuer securities collateralized by non-residential properties , primarily retail properties , office buildings , and multi-family housing . |
| `text_10` | × 21 | ✓ 7 | the agency commercial mortgage-backed securities portfolio was &#36; 2.0 billion fair value at december 31 , 2012 consisting of multi-family housing . |
| `text_11` | × 28 | × 35 | substantially all of the securities are the most senior tranches in the subordination structure . |
| `text_12` | ✓ 15 | ✓ 17 | there were no otti credit losses on commercial mortgage- backed securities during 2012 . |
| `text_13` | × 19 | × 22 | asset-backed securities the fair value of the asset-backed securities portfolio was &#36; 6.5 billion at december 31 , 2012 and consisted of fixed-rate and floating-rate , private-issuer securities collateralized primarily by various consumer credit products , including residential mortgage loans , credit cards , automobile loans , and student loans . |
| `text_14` | × 29 | × 29 | substantially all of the securities are senior tranches in the securitization structure and have credit protection in the form of credit enhancement , over-collateralization and/or excess spread accounts . |
| `text_15` | ✓ 18 | × 23 | we recorded otti credit losses of &#36; 11 million on asset- backed securities during 2012 . |
| `text_16` | × 20 | ✓ 15 | all of the securities are collateralized by first lien and second lien residential mortgage loans and are rated below investment grade . |
| `text_17` | × 24 | × 30 | as of december 31 , 2012 , the noncredit portion of impairment recorded in accumulated other comprehensive income for asset-backed securities for which we have recorded an otti credit loss totaled &#36; 52 million and the related securities had a fair value of &#36; 603 million . |
| `text_18` | × 23 | × 32 | for the sub-investment grade investment securities ( available for sale and held to maturity ) for which we have not recorded an otti loss through december 31 , 2012 , the fair value was &#36; 47 million , with unrealized net losses of &#36; 3 million . |
| `text_19` | × 30 | × 33 | the results of our security-level assessments indicate that we will recover the cost basis of these securities . |
| `text_20` | × 31 | × 37 | note 8 investment securities in the notes to consolidated financial statements in item 8 of this report provides additional information on otti losses and further detail regarding our process for assessing otti . |
| `text_21` | ✓ 12 | × 19 | if current housing and economic conditions were to worsen , and if market volatility and illiquidity were to worsen , or if market interest rates were to increase appreciably , the valuation of our investment securities portfolio could be adversely affected and we could incur additional otti credit losses that would impact our consolidated income statement . |
| `text_22` ★ | × 32 | × 21 | loans held for sale table 15 : loans held for sale in millions december 31 december 31 . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 36 | × 36 | In millions | December 312012 | December 312011 |
| 1 | `table_1` | ✓ 10 | ✓ 8 | Commercial mortgages at fair value | &#36;772 | &#36;843 |
| 2 | `table_2` | ✓ 14 | ✓ 4 | Commercial mortgages at lower of cost or market | 620 | 451 |
| 3 | `table_3` | ✓ 2 | ✓ 5 | Total commercial mortgages | 1,392 | 1,294 |
| 4 | `table_4` | ✓ 4 | ✓ 6 | Residential mortgages at fair value | 2,096 | 1,415 |
| 5 | `table_5` | ✓ 7 | ✓ 1 | Residential mortgages at lower of cost or market | 124 | 107 |
| 6 | `table_6` ★ | ✓ 1 | ✓ 3 | Total residential mortgages | 2,220 | 1,522 |
| 7 | `table_7` | × 37 | × 28 | Other | 81 | 120 |
| 8 | `table_8` | ✓ 3 | × 24 | Total | &#36;3,693 | &#36;2,936 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_23` | × 33 | ✓ 16 | we stopped originating commercial mortgage loans held for sale designated at fair value in 2008 and continue pursuing opportunities to reduce these positions at appropriate prices . |
| `text_24` | ✓ 6 | ✓ 11 | at december 31 , 2012 , the balance relating to these loans was &#36; 772 million , compared to &#36; 843 million at december 31 , 2011 . |
| `text_25` | ✓ 9 | ✓ 9 | we sold &#36; 32 million in unpaid principal balances of these commercial mortgage loans held for sale carried at fair value in 2012 and sold &#36; 25 million in 2011 . |
| `text_26` | × 34 | × 34 | the pnc financial services group , inc . |
| `text_27` | × 35 | × 27 | 2013 form 10-k 49 . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 36 | × 36 | in millions the in millions of december 312012 is december 312012 ; the in millions of december 312011 is december 312011 ; |
| `table_1` | ✓ 10 | ✓ 8 | in millions the commercial mortgages at fair value of december 312012 is &#36; 772 ; the commercial mortgages at fair value of december 312011 is &#36; 843 ; |
| `table_2` | ✓ 14 | ✓ 4 | in millions the commercial mortgages at lower of cost or market of december 312012 is 620 ; the commercial mortgages at lower of cost or market of december 312011 is 451 ; |
| `table_3` | ✓ 2 | ✓ 5 | in millions the total commercial mortgages of december 312012 is 1392 ; the total commercial mortgages of december 312011 is 1294 ; |
| `table_4` | ✓ 4 | ✓ 6 | in millions the residential mortgages at fair value of december 312012 is 2096 ; the residential mortgages at fair value of december 312011 is 1415 ; |
| `table_5` | ✓ 7 | ✓ 1 | in millions the residential mortgages at lower of cost or market of december 312012 is 124 ; the residential mortgages at lower of cost or market of december 312011 is 107 ; |
| `table_6` ★ | ✓ 1 | ✓ 3 | in millions the total residential mortgages of december 312012 is 2220 ; the total residential mortgages of december 312011 is 1522 ; |
| `table_7` | × 37 | × 28 | in millions the other of december 312012 is 81 ; the other of december 312011 is 120 ; |
| `table_8` | ✓ 3 | × 24 | in millions the total of december 312012 is &#36; 3693 ; the total of december 312011 is &#36; 2936 ; |

</details>

[Back to contents](#contents)

<a id="case-09"></a>

## 09 · B · ETR/2011/page_301.pdf-3

> what was entergy gulf states louisiana 2019s receivables from the money pool from 2008 to 2011 in millions

Only TF-IDF retained all marked items. Annual report `ETR/2011`, page `page_301.pdf`. Each method kept **13/27** items. FinQA marked **1** item.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_2` | ✓ 10 | × 20 | Source row 2 · &#36;23,596 · &#36;63,003 · &#36;50,131 · &#36;11,589 |

**First row of the original table** 2011 · 2010 · 2009 · 2008

**Last text item before the table** `text_4` entergy gulf states louisiana 2019s receivables from the money pool were as follows as of december 31 for each of the following years: .

**Manual audit notes**

- **Required figures or conditions** The sentence `text_4` identifies money pool receivables as of December 31 of each year. The rows `table_0`, `table_1` and `table_2` give the years, units (thousands of USD) and balances, respectively. Converted to millions of USD as requested, the balances from 2008 through 2011 were 11.589, 50.131, 63.003 and 23.596.
- **TF-IDF** **Sufficient to report the annual balances.** The rows giving the years, units and amounts rank 2, 11 and 10, all within the top 13. If the question calls for the four-year mean, it is USD 37.07975 million.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Insufficient to calculate the answer. No alternative evidence was found.** The sole marked item, the balances in `table_2`, ranks 20. The excerpt explains the receivables but gives no annual balance. Neither the credit limits nor the storm reserves can substitute for those balances.
- **Explanation** MiniLM retained the introductory sentence but missed the data row. The question does not ask for a mean. FinQA's written answer, `37079.75`, corresponds to the four-year mean in thousands of USD. The annotated program computes (148319 + 4) ÷ 2 and returns `74161.5`, which conflicts with the written answer.

<details>
<summary>Full page and items retained by each method (27 candidates)</summary>

**TF-IDF top 13 items** `text_4`, `table_0`, `text_0`, `text_5`, `text_13`, `text_18`, `text_11`, `text_14`, `text_9`, `table_2`, `table_1`, `text_17`, `text_23`

**MiniLM top 13 items** `text_4`, `text_13`, `text_6`, `text_20`, `text_8`, `text_0`, `text_23`, `text_22`, `text_18`, `text_21`, `text_9`, `text_17`, `text_14`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 3 | ✓ 6 | entergy gulf states louisiana , l.l.c . |
| `text_1` | × 15 | × 17 | management 2019s financial discussion and analysis all debt and common and preferred equity/membership interest issuances by entergy gulf states louisiana require prior regulatory approval . |
| `text_2` | × 25 | × 26 | preferred equity/membership interest and debt issuances are also subject to issuance tests set forth in its bond indentures and other agreements . |
| `text_3` | × 20 | × 18 | entergy gulf states louisiana has sufficient capacity under these tests to meet its foreseeable capital needs . |
| `text_4` | ✓ 1 | ✓ 1 | entergy gulf states louisiana 2019s receivables from the money pool were as follows as of december 31 for each of the following years: . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 | Original column 4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 2 | × 23 | 2011 | 2010 | 2009 | 2008 |
| 1 | `table_1` | ✓ 11 | × 22 | (In Thousands) |  |  |  |
| 2 | `table_2` ★ | ✓ 10 | × 20 | &#36;23,596 | &#36;63,003 | &#36;50,131 | &#36;11,589 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_5` | ✓ 4 | × 19 | see note 4 to the financial statements for a description of the money pool . |
| `text_6` | × 21 | ✓ 3 | entergy gulf states louisiana has a credit facility in the amount of &#36; 100 million scheduled to expire in august 2012 . |
| `text_7` | × 17 | × 24 | no borrowings were outstanding under the credit facility as of december 31 , 2011 . |
| `text_8` | × 24 | ✓ 5 | entergy gulf states louisiana obtained short-term borrowing authorization from the ferc under which it may borrow through october 2013 , up to the aggregate amount , at any one time outstanding , of &#36; 200 million . |
| `text_9` | ✓ 9 | ✓ 11 | see note 4 to the financial statements for further discussion of entergy gulf states louisiana 2019s short-term borrowing limits . |
| `text_10` | × 22 | × 14 | entergy gulf states louisiana has also obtained an order from the ferc authorizing long-term securities issuances through july 2013 . |
| `text_11` | ✓ 7 | × 21 | hurricane gustav and hurricane ike in september 2008 , hurricane gustav and hurricane ike caused catastrophic damage to entergy gulf states louisiana 2019s service territory . |
| `text_12` | × 26 | × 25 | the storms resulted in widespread power outages , significant damage to distribution , transmission , and generation infrastructure , and the loss of sales during the power outages . |
| `text_13` | ✓ 5 | ✓ 2 | in october 2008 , entergy gulf states louisiana drew all of its &#36; 85 million funded storm reserve . |
| `text_14` | ✓ 8 | ✓ 13 | on october 15 , 2008 , the lpsc approved entergy gulf states louisiana 2019s request to defer and accrue carrying cost on unrecovered storm expenditures during the period the company seeks regulatory recovery . |
| `text_15` | × 27 | × 27 | the approval was without prejudice to the ultimate resolution of the total amount of prudently incurred storm cost or final carrying cost rate . |
| `text_16` | × 16 | × 16 | entergy gulf states louisiana and entergy louisiana filed their hurricane gustav and hurricane ike storm cost recovery case with the lpsc in may 2009 . |
| `text_17` | ✓ 12 | ✓ 12 | in september 2009 , entergy gulf states louisiana and entergy louisiana and the louisiana utilities restoration corporation ( lurc ) , an instrumentality of the state of louisiana , filed with the lpsc an application requesting that the lpsc grant financing orders authorizing the financing of entergy gulf states louisiana 2019s and entergy louisiana 2019s storm costs , storm reserves , and issuance costs pursuant to act 55 of the louisiana regular session of 2007 ( act 55 financings ) . |
| `text_18` | ✓ 6 | ✓ 9 | entergy gulf states louisiana 2019s and entergy louisiana 2019s hurricane katrina and hurricane rita storm costs were financed primarily by act 55 financings , as discussed below . |
| `text_19` | × 23 | × 15 | entergy gulf states louisiana and entergy louisiana also filed an application requesting lpsc approval for ancillary issues including the mechanism to flow charges and act 55 financing savings to customers via a storm cost offset rider . |
| `text_20` | × 14 | ✓ 4 | in december 2009 , entergy gulf states louisiana and entergy louisiana entered into a stipulation agreement with the lpsc staff that provides for total recoverable costs of approximately &#36; 234 million for entergy gulf states louisiana and &#36; 394 million for entergy louisiana , including carrying costs . |
| `text_21` | × 18 | ✓ 10 | under this stipulation , entergy gulf states louisiana agrees not to recover &#36; 4.4 million and entergy louisiana agrees not to recover &#36; 7.2 million of their storm restoration spending . |
| `text_22` | × 19 | ✓ 8 | the stipulation also permits replenishing entergy gulf states louisiana's storm reserve in the amount of &#36; 90 million and entergy louisiana's storm reserve in the amount of &#36; 200 million when the act 55 financings are accomplished . |
| `text_23` | ✓ 13 | ✓ 7 | in march and april 2010 , entergy gulf states louisiana , entergy louisiana , and other parties to the proceeding filed with the lpsc an uncontested stipulated settlement that includes these terms and also includes entergy gulf states louisiana 2019s and entergy louisiana's proposals under the act 55 financings , which includes a commitment to pass on to customers a minimum of &#36; 15.5 . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 2 | × 23 | 2011 the 2011 of 2010 is 2010 ; the 2011 of 2009 is 2009 ; the 2011 of 2008 is 2008 ; |
| `table_1` | ✓ 11 | × 22 | 2011 the ( in thousands ) of 2010 is ( in thousands ) ; the ( in thousands ) of 2009 is ( in thousands ) ; the ( in thousands ) of 2008 is ( in thousands ) ; |
| `table_2` ★ | ✓ 10 | × 20 | 2011 the &#36; 23596 of 2010 is &#36; 63003 ; the &#36; 23596 of 2009 is &#36; 50131 ; the &#36; 23596 of 2008 is &#36; 11589 ; |

</details>

[Back to contents](#contents)

<a id="case-10"></a>

## 10 · B · DVN/2012/page_77.pdf-2

> what percentage of total debt maturity occurred in 2018 and thereafter?

Only TF-IDF retained all marked items. Annual report `DVN/2012`, page `page_77.pdf`. Each method kept **13/26** items. FinQA marked **3** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_5` | ✓ 1 | ✓ 12 | Source row 5 · 2018 and thereafter · 6,725 |
| `table_6` | ✓ 5 | × 21 | Source row 6 · Total · &#36;11,664 |
| `text_0` | ✓ 10 | ✓ 4 | devon energy corporation and subsidiaries notes to consolidated financial statements 2013 ( continued ) debt maturities as of december 31 , 2012 , excluding premiums and discounts , are as follows ( in millions ) : . |

**First row of the original table** 2013 · &#36;3,189

**Last text item before the table** `text_0` ★ devon energy corporation and subsidiaries notes to consolidated financial statements 2013 ( continued ) debt maturities as of december 31 , 2012 , excluding premiums and discounts , are as follows ( in millions ) : .

**Manual audit notes**

- **Required figures or conditions** At year-end 2012, debt due in 2018 and thereafter was USD 6,725 million out of total maturities of USD 11,664 million. Both amounts exclude premiums and discounts. The share was approximately 57.66%.
- **TF-IDF** **Sufficient without alternative evidence.** The top 13 contain `table_5`, `table_6` and `text_0`, which supply the numerator, the denominator and the basis for the amounts.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Partial answer only.** MiniLM retained `text_0` and `table_5` but missed the total in `table_6` at rank 21. The remaining rows do not provide enough annual amounts to reconstruct the denominator.
- **Explanation** MiniLM identified the maturity period named in the question but missed the total needed to calculate the share.

<details>
<summary>Full page and items retained by each method (26 candidates)</summary>

**TF-IDF top 13 items** `table_5`, `text_15`, `text_10`, `text_11`, `table_6`, `text_3`, `text_2`, `text_13`, `text_12`, `text_0`, `text_1`, `text_4`, `text_5`

**MiniLM top 13 items** `text_10`, `text_15`, `text_17`, `text_0`, `text_2`, `text_13`, `text_11`, `text_4`, `text_12`, `text_3`, `text_8`, `table_5`, `text_7`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` ★ | ✓ 10 | ✓ 4 | devon energy corporation and subsidiaries notes to consolidated financial statements 2013 ( continued ) debt maturities as of december 31 , 2012 , excluding premiums and discounts , are as follows ( in millions ) : . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 |
| --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 22 | × 26 | 2013 | &#36;3,189 |
| 1 | `table_1` | × 23 | × 24 | 2014 | 500 |
| 2 | `table_2` | × 24 | × 20 | 2015 | — |
| 3 | `table_3` | × 25 | × 17 | 2016 | 500 |
| 4 | `table_4` | × 26 | × 18 | 2017 | 750 |
| 5 | `table_5` ★ | ✓ 1 | ✓ 12 | 2018 and thereafter | 6,725 |
| 6 | `table_6` ★ | ✓ 5 | × 21 | Total | &#36;11,664 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_1` | ✓ 11 | × 14 | credit lines devon has a &#36; 3.0 billion syndicated , unsecured revolving line of credit ( the 201csenior credit facility 201d ) . |
| `text_2` | ✓ 7 | ✓ 5 | the senior credit facility has an initial maturity date of october 24 , 2017 . |
| `text_3` | ✓ 6 | ✓ 10 | however , prior to the maturity date , devon has the option to extend the maturity for up to two additional one-year periods , subject to the approval of the lenders . |
| `text_4` | ✓ 12 | ✓ 8 | amounts borrowed under the senior credit facility may , at the election of devon , bear interest at various fixed rate options for periods of up to twelve months . |
| `text_5` | ✓ 13 | × 23 | such rates are generally less than the prime rate . |
| `text_6` | × 14 | × 25 | however , devon may elect to borrow at the prime rate . |
| `text_7` | × 15 | ✓ 13 | the senior credit facility currently provides for an annual facility fee of &#36; 3.8 million that is payable quarterly in arrears . |
| `text_8` | × 16 | ✓ 11 | as of december 31 , 2012 , there were no borrowings under the senior credit facility . |
| `text_9` | × 17 | × 19 | the senior credit facility contains only one material financial covenant . |
| `text_10` | ✓ 3 | ✓ 1 | this covenant requires devon 2019s ratio of total funded debt to total capitalization , as defined in the credit agreement , to be no greater than 65 percent . |
| `text_11` | ✓ 4 | ✓ 7 | the credit agreement contains definitions of total funded debt and total capitalization that include adjustments to the respective amounts reported in the accompanying financial statements . |
| `text_12` | ✓ 9 | ✓ 9 | also , total capitalization is adjusted to add back noncash financial write-downs such as full cost ceiling impairments or goodwill impairments . |
| `text_13` | ✓ 8 | ✓ 6 | as of december 31 , 2012 , devon was in compliance with this covenant with a debt-to- capitalization ratio of 25.4 percent . |
| `text_14` | × 18 | × 16 | commercial paper devon has access to &#36; 5.0 billion of short-term credit under its commercial paper program . |
| `text_15` | ✓ 2 | ✓ 2 | commercial paper debt generally has a maturity of between 1 and 90 days , although it can have a maturity of up to 365 days , and bears interest at rates agreed to at the time of the borrowing . |
| `text_16` | × 19 | × 15 | the interest rate is generally based on a standard index such as the federal funds rate , libor , or the money market rate as found in the commercial paper market . |
| `text_17` | × 20 | ✓ 3 | as of december 31 , 2012 , devon 2019s weighted average borrowing rate on its commercial paper borrowings was 0.37 percent . |
| `text_18` | × 21 | × 22 | other debentures and notes following are descriptions of the various other debentures and notes outstanding at december 31 , 2012 , as listed in the table presented at the beginning of this note. . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 22 | × 26 | 2013 the 2013 of &#36; 3189 is &#36; 3189 ; |
| `table_1` | × 23 | × 24 | 2013 the 2014 of &#36; 3189 is 500 ; |
| `table_2` | × 24 | × 20 | 2013 the 2015 of &#36; 3189 is 2014 ; |
| `table_3` | × 25 | × 17 | 2013 the 2016 of &#36; 3189 is 500 ; |
| `table_4` | × 26 | × 18 | 2013 the 2017 of &#36; 3189 is 750 ; |
| `table_5` ★ | ✓ 1 | ✓ 12 | 2013 the 2018 and thereafter of &#36; 3189 is 6725 ; |
| `table_6` ★ | ✓ 5 | × 21 | 2013 the total of &#36; 3189 is &#36; 11664 ; |

</details>

[Back to contents](#contents)

<a id="case-11"></a>

## 11 · B · IP/2006/page_31.pdf-3

> what was the industrial packaging profit margin in 2004

Only TF-IDF retained all marked items. Annual report `IP/2006`, page `page_31.pdf`. Each method kept **19/39** items. FinQA marked **2** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_1` | ✓ 9 | × 20 | Source row 1 · Sales · &#36;4,925 · &#36;4,625 · &#36;4,545 |
| `table_2` | ✓ 3 | ✓ 15 | Source row 2 · Operating Profit · &#36;399 · &#36;219 · &#36;373 |

**First row of the original table** &lt;i&gt;In millions&lt;/i&gt; · 2006 · 2005 · 2004

**Last text item before the table** `text_17` industrial packaging in millions 2006 2005 2004 .

**Manual audit notes**

- **Required figures or conditions** In 2004, the industrial packaging segment reported operating profit of USD 373 million (`table_2`) and sales of USD 4,545 million (`table_1`). The 2004 column gives a margin of 373 ÷ 4,545 × 100% ≈ 8.2%.
- **TF-IDF** **Sufficient without alternative evidence.** The operating profit row ranked 3 and the sales row ranked 9, both within the top 19.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Partial answer only.** The operating profit row ranked 15 and the sales row ranked 20. `text_12` gives only the sales growth rate. `text_19`, `text_25`, and `text_29` report sales for individual businesses. No alternative evidence in the retained items establishes total segment sales.
- **Explanation** At the same 19-item budget, TF-IDF retained both the numerator and denominator, while MiniLM ranked the denominator one place below the cutoff.

<details>
<summary>Full page and items retained by each method (39 candidates)</summary>

**TF-IDF top 19 items** `text_17`, `text_12`, `table_2`, `text_10`, `text_35`, `table_0`, `text_26`, `text_11`, `table_1`, `text_13`, `text_31`, `text_22`, `text_19`, `text_29`, `text_25`, `text_28`, `text_0`, `text_1`, `text_2`

**MiniLM top 19 items** `text_12`, `text_17`, `text_10`, `text_26`, `text_11`, `text_28`, `text_14`, `text_19`, `text_29`, `text_27`, `text_31`, `text_13`, `text_22`, `text_33`, `table_2`, `text_35`, `text_23`, `text_25`, `text_30`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 17 | × 22 | reflects the contribution from higher net sales , parti- ally offset by higher input costs for energy , wood and freight . |
| `text_1` | ✓ 18 | × 27 | entering 2007 , earnings in the first quarter are expected to improve compared with the 2006 fourth quarter due primarily to reduced manufacturing costs reflecting the completion of the mill opti- mization project in brazil in the fourth quarter . |
| `text_2` | ✓ 19 | × 32 | sales volumes are expected to be seasonally better in the u.s . |
| `text_3` | × 20 | × 29 | uncoated paper and market pulp businesses , but seasonally weaker in the russian paper business . |
| `text_4` | × 21 | × 34 | average sales price realizations should improve as we continue to implement previously announced price increases in europe and brazil , although u.s . |
| `text_5` | × 22 | × 31 | average price realizations are expected to remain flat . |
| `text_6` | × 23 | × 33 | wood costs are anticipated to be higher due to supply difficulties in the winter months , and energy costs will be mixed . |
| `text_7` | × 24 | × 30 | the first-quarter 2007 acquisition of the luiz antonio mill in brazil will provide incremental earnings . |
| `text_8` | × 25 | × 26 | during 2007 , the pensacola , florida mill will be converted to produce container- board , reducing future u.s . |
| `text_9` | × 26 | × 21 | production capacity for uncoated freesheet paper . |
| `text_10` | ✓ 4 | ✓ 3 | industrial packaging demand for industrial packaging products is closely correlated with non-durable industrial goods pro- duction in the united states , as well as with demand for processed foods , poultry , meat and agricultural products . |
| `text_11` | ✓ 8 | ✓ 5 | in addition to prices and volumes , major factors affecting the profitability of industrial pack- aging are raw material and energy costs , manufacturing efficiency and product mix . |
| `text_12` | ✓ 2 | ✓ 1 | industrial packaging net sales for 2006 increased 6% ( 6 % ) compared with 2005 and 8% ( 8 % ) compared with 2004 . |
| `text_13` | ✓ 10 | ✓ 12 | operating profits in 2006 were 82% ( 82 % ) higher than in 2005 and 7% ( 7 % ) higher than in 2004 . |
| `text_14` | × 27 | ✓ 7 | benefits from improved price realizations ( &#36; 156 million ) , sales volume increases ( &#36; 29 million ) , a more favorable mix ( &#36; 21 million ) , reduced market related downtime ( &#36; 25 million ) and strong mill performance ( &#36; 43 million ) were partially offset by the effects of higher raw material costs ( &#36; 12 million ) , higher freight costs ( &#36; 48 million ) , higher converting operations costs ( &#36; 21 mil- lion ) and other costs ( &#36; 26 million ) . |
| `text_15` | × 28 | × 36 | in addition , a gain of &#36; 13 million was recognized in 2006 related to a sale of property in spain . |
| `text_16` | × 29 | × 28 | the segment took 135000 tons of downtime in 2006 , none of which was market-related , compared with 370000 tons of downtime in 2005 , which included 230000 tons of lack-of-order downtime . |
| `text_17` | ✓ 1 | ✓ 2 | industrial packaging in millions 2006 2005 2004 . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 | Original column 4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 6 | × 37 | &lt;i&gt;In millions&lt;/i&gt; | 2006 | 2005 | 2004 |
| 1 | `table_1` ★ | ✓ 9 | × 20 | Sales | &#36;4,925 | &#36;4,625 | &#36;4,545 |
| 2 | `table_2` ★ | ✓ 3 | ✓ 15 | Operating Profit | &#36;399 | &#36;219 | &#36;373 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_18` | × 30 | × 38 | u.s . |
| `text_19` | ✓ 13 | ✓ 8 | containerboard net sales for 2006 were &#36; 955 million , compared with &#36; 895 million in 2005 and &#36; 950 million for 2004 . |
| `text_20` | × 31 | × 25 | average sales price realizations in the first quarter of 2006 began the year below first-quarter 2005 levels , but improved sig- nificantly during the second quarter and were higher than in 2005 for the remainder of the year . |
| `text_21` | × 32 | × 23 | sales volumes were higher throughout 2006 . |
| `text_22` | ✓ 12 | ✓ 13 | operating profits in 2006 were more than double 2005 levels , and 68% ( 68 % ) higher than in 2004 . |
| `text_23` | × 33 | ✓ 17 | the favorable impacts of the higher average sales price realizations , higher sales volumes , reduced lack-of-order downtime and strong mill performance were only partially offset by higher input costs for freight , chemicals and energy . |
| `text_24` | × 34 | × 39 | u.s . |
| `text_25` | ✓ 15 | ✓ 18 | converting operations net sales totaled &#36; 2.8 billion in 2006 , &#36; 2.6 billion in 2005 and &#36; 2.3 bil- lion in 2004 . |
| `text_26` | ✓ 7 | ✓ 4 | sales volumes throughout the year in 2006 were above 2005 levels , reflecting solid market demand for boxes and packaging solutions . |
| `text_27` | × 35 | ✓ 10 | in the first two quarters of 2006 , margins were favorable compared with the prior year as average sales prices outpaced containerboard cost increases , but average margins began to decline in the third quarter as containerboard increases outpaced the increase in box prices . |
| `text_28` | ✓ 16 | ✓ 6 | operating profits in 2006 decreased 72% ( 72 % ) from 2005 and 86% ( 86 % ) from 2004 levels , primarily due to higher distribution , utility and raw material costs , and inventory adjustment charges . |
| `text_29` | ✓ 14 | ✓ 9 | european container net sales for 2006 were &#36; 1.0 billion , compared with &#36; 883 million in 2005 and &#36; 865 million in 2004 . |
| `text_30` | × 36 | ✓ 19 | the increase was principally due to contributions from the moroccan box plants acquired in the fourth quarter of 2005 , although sales volumes for the rest of the business were also slightly higher . |
| `text_31` | ✓ 11 | ✓ 11 | operating profits in 2006 were up 31% ( 31 % ) compared with 2005 and 6% ( 6 % ) compared with 2004 . |
| `text_32` | × 37 | × 35 | this increase included a &#36; 13 million gain on the sale of property in spain as well as the increased contributions from the moroccan acquisition , parti- ally offset by higher energy costs . |
| `text_33` | × 38 | ✓ 14 | international paper distribution lim- ited , our asian box and containerboard business , had net sales for 2006 of &#36; 182 million . |
| `text_34` | × 39 | × 24 | in 2005 , net sales were &#36; 104 million subsequent to international paper 2019s acquisition of a majority interest in august 2005 . |
| `text_35` | ✓ 5 | ✓ 16 | this business generated a small operating profit in 2006 , compared with a small loss in 2005. . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 6 | × 37 | in millions the in millions of 2006 is 2006 ; the in millions of 2005 is 2005 ; the in millions of 2004 is 2004 ; |
| `table_1` ★ | ✓ 9 | × 20 | in millions the sales of 2006 is &#36; 4925 ; the sales of 2005 is &#36; 4625 ; the sales of 2004 is &#36; 4545 ; |
| `table_2` ★ | ✓ 3 | ✓ 15 | in millions the operating profit of 2006 is &#36; 399 ; the operating profit of 2005 is &#36; 219 ; the operating profit of 2004 is &#36; 373 ; |

</details>

[Back to contents](#contents)

<a id="case-12"></a>

## 12 · B · ETR/2003/page_157.pdf-2

> what portion of the total entergy staff is employed at entergy operations?

Only TF-IDF retained all marked items. Annual report `ETR/2003`, page `page_157.pdf`. Each method kept **10/21** items. FinQA marked **2** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_6` | ✓ 2 | ✓ 5 | Source row 6 · Entergy Operations · 2,902 |
| `table_12` | ✓ 1 | × 11 | Source row 12 · Total Entergy · 14,773 |

**First row of the original table** Entergy Arkansas · 1,516

**Last text item before the table** `text_6` as of december 31 , 2003 , entergy employed 14773 people. .

**Manual audit notes**

- **Required figures or conditions** As of 2003-12-31, Entergy Operations employed 2,902 people out of 14,773 across Entergy. The share was 2,902 ÷ 14,773 × 100% ≈ 19.64%. FinQA's written answer is 19.6%.
- **TF-IDF** **Sufficient to answer.** The group total (`table_12`) ranked 1 and the division's headcount (`table_6`) ranked 2. Both marked items were retained.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient with alternative evidence.** The total row (`table_12`) ranked 11, just outside the top 10. At rank 2, `text_6` gives the same group headcount of 14,773 on the same date. At rank 5, `table_6` gives the division's headcount of 2,902.
- **Explanation** The total headcount appears in both the table and the text. MiniLM missed the marked table row but retained the same denominator in the text.

<details>
<summary>Full page and items retained by each method (21 candidates)</summary>

**TF-IDF top 10 items** `table_12`, `table_6`, `table_8`, `table_10`, `text_6`, `table_0`, `table_2`, `table_3`, `table_7`, `table_5`

**MiniLM top 10 items** `text_5`, `text_6`, `text_2`, `table_7`, `table_6`, `text_0`, `table_9`, `table_8`, `table_3`, `table_2`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | × 16 | ✓ 6 | part i item 1 entergy corporation , domestic utility companies , and system energy research spending entergy is a member of the electric power research institute ( epri ) . |
| `text_1` | × 18 | × 21 | epri conducts a broad range of research in major technical fields related to the electric utility industry . |
| `text_2` | × 15 | ✓ 3 | entergy participates in various epri projects based on entergy's needs and available resources . |
| `text_3` | × 19 | × 20 | the domestic utility companies contributed &#36; 1.5 million in 2003 , &#36; 2.1 million in 2002 , and &#36; 4 million in 2001 to epri . |
| `text_4` | × 20 | × 19 | the non-utility nuclear business contributed &#36; 3 million in 2003 and 2002 and &#36; 2 million in 2001 to epri . |
| `text_5` | × 17 | ✓ 1 | employees employees are an integral part of entergy's commitment to serving its customers . |
| `text_6` | ✓ 5 | ✓ 2 | as of december 31 , 2003 , entergy employed 14773 people. . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 |
| --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 6 | × 15 | Entergy Arkansas | 1,516 |
| 1 | `table_1` | × 11 | × 14 | Entergy Gulf States | 1,676 |
| 2 | `table_2` | ✓ 7 | ✓ 10 | Entergy Louisiana | 918 |
| 3 | `table_3` | ✓ 8 | ✓ 9 | Entergy Mississippi | 810 |
| 4 | `table_4` | × 12 | × 12 | Entergy New Orleans | 375 |
| 5 | `table_5` | ✓ 10 | × 17 | System Energy | - |
| 6 | `table_6` ★ | ✓ 2 | ✓ 5 | Entergy Operations | 2,902 |
| 7 | `table_7` | ✓ 9 | ✓ 4 | Entergy Services | 2,755 |
| 8 | `table_8` | ✓ 3 | ✓ 8 | Entergy Nuclear Operations | 3,357 |
| 9 | `table_9` | × 14 | ✓ 7 | Other subsidiaries | 255 |
| 10 | `table_10` | ✓ 4 | × 13 | Total Full-time | 14,564 |
| 11 | `table_11` | × 13 | × 16 | Part-time | 209 |
| 12 | `table_12` ★ | ✓ 1 | × 11 | Total Entergy | 14,773 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_7` | × 21 | × 18 | approximately 4900 employees are represented by the international brotherhood of electrical workers union , the utility workers union of america , and the international brotherhood of teamsters union. . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 6 | × 15 | entergy arkansas the entergy arkansas of 1516 is 1516 ; |
| `table_1` | × 11 | × 14 | entergy arkansas the entergy gulf states of 1516 is 1676 ; |
| `table_2` | ✓ 7 | ✓ 10 | entergy arkansas the entergy louisiana of 1516 is 918 ; |
| `table_3` | ✓ 8 | ✓ 9 | entergy arkansas the entergy mississippi of 1516 is 810 ; |
| `table_4` | × 12 | × 12 | entergy arkansas the entergy new orleans of 1516 is 375 ; |
| `table_5` | ✓ 10 | × 17 | entergy arkansas the system energy of 1516 is - ; |
| `table_6` ★ | ✓ 2 | ✓ 5 | entergy arkansas the entergy operations of 1516 is 2902 ; |
| `table_7` | ✓ 9 | ✓ 4 | entergy arkansas the entergy services of 1516 is 2755 ; |
| `table_8` | ✓ 3 | ✓ 8 | entergy arkansas the entergy nuclear operations of 1516 is 3357 ; |
| `table_9` | × 14 | ✓ 7 | entergy arkansas the other subsidiaries of 1516 is 255 ; |
| `table_10` | ✓ 4 | × 13 | entergy arkansas the total full-time of 1516 is 14564 ; |
| `table_11` | × 13 | × 16 | entergy arkansas the part-time of 1516 is 209 ; |
| `table_12` ★ | ✓ 1 | × 11 | entergy arkansas the total entergy of 1516 is 14773 ; |

</details>

[Back to contents](#contents)

<a id="case-13"></a>

## 13 · B · AAL/2013/page_172.pdf-1

> what portion of the total bankruptcy settlement obligations are related to labor deemed claims?

Only TF-IDF retained all marked items. Annual report `AAL/2013`, page `page_172.pdf`. Each method kept **13/26** items. FinQA marked **2** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_2` | ✓ 2 | ✓ 7 | Source row 2 · Labor-related deemed claim · 849 |
| `table_3` | ✓ 6 | × 16 | Source row 3 · Total · &#36;5,424 |

**First row of the original table** AAG Series A Preferred Stock · &#36;3,329

**Last text item before the table** `text_1` bankruptcy settlement obligations as of december 31 , 2013 , the components of "claims and other bankruptcy settlement obligations" on american's consolidated balance sheet are as follows ( in millions ) : .

**Manual audit notes**

- **Required figures or conditions** As of 2013-12-31, American reported a labor-related deemed claim of USD 849 million (`table_2`) and total bankruptcy settlement obligations of USD 5,424 million (`table_3`). The share was 849 ÷ 5,424 ≈ 15.7%.
- **TF-IDF** **Sufficient to answer.** The top 13 included `table_2` (rank 2) and `table_3` (rank 6). `text_1` (rank 1) gives the reporting date and units.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Partial answer only.** Both `table_2` (rank 7) and `text_19` (rank 6) give 849. The total row (`table_3`) ranked 16. The retained row text includes 3,329 for Series A preferred stock, but another component of 1,246 (`table_1`, rank 15) is missing. The retained amounts therefore fall short of what is needed to reconstruct the total.
- **Explanation** MiniLM retained the same year-end labor liability twice. The approximately USD 1.7 billion in the retained text represents the estimated fair value of the shares to be distributed for that claim. It cannot substitute for total settlement obligations.

<details>
<summary>Full page and items retained by each method (26 candidates)</summary>

**TF-IDF top 13 items** `text_1`, `table_2`, `text_10`, `text_9`, `text_2`, `table_3`, `text_13`, `text_15`, `table_1`, `text_17`, `text_16`, `text_18`, `text_12`

**MiniLM top 13 items** `text_1`, `text_16`, `text_10`, `text_15`, `text_9`, `text_19`, `table_2`, `text_21`, `text_13`, `text_12`, `text_14`, `text_2`, `text_17`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | × 15 | × 14 | table of contents 3 . |
| `text_1` | ✓ 1 | ✓ 1 | bankruptcy settlement obligations as of december 31 , 2013 , the components of "claims and other bankruptcy settlement obligations" on american's consolidated balance sheet are as follows ( in millions ) : . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 |
| --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 26 | × 19 | AAG Series A Preferred Stock | &#36;3,329 |
| 1 | `table_1` | ✓ 9 | × 15 | Single-dip equity obligations | 1,246 |
| 2 | `table_2` ★ | ✓ 2 | ✓ 7 | Labor-related deemed claim | 849 |
| 3 | `table_3` ★ | ✓ 6 | × 16 | Total | &#36;5,424 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_2` | ✓ 5 | ✓ 12 | as a mechanism for satisfying double-dip unsecured claims and a portion of single-dip unsecured claims , the plan of reorganization provided that such claimholders receive the mandatorily convertible aag series a preferred stock . |
| `text_3` | × 16 | × 20 | aag's series a preferred stock , while outstanding , votes and participates in accordance with the terms of the underlying certificate of designation . |
| `text_4` | × 17 | × 23 | one quarter of the shares of aag series a preferred stock is mandatorily convertible on each of the 30 th , 60th , 90th and 120th days after the effective date . |
| `text_5` | × 18 | × 26 | in addition , subject to certain limitations , holders of aag series a preferred stock may elect to convert up to 10 million shares of aag series a preferred stock during each 30-day period following the effective date thereby reducing the number of aag series a preferred stock to be converted on the 120 th day after the effective date . |
| `text_6` | × 19 | × 21 | the initial stated value of each share of aag series a preferred stock is &#36; 25.00 and accrues dividends at 6.25% ( 6.25 % ) per annum , calculated daily , while outstanding . |
| `text_7` | × 20 | × 24 | additionally , aag series a preferred stock converts to aag common stock based upon the volume weighted average price of the shares of aag common stock on the five trading days immediately preceding the conversion date , at a 3.5% ( 3.5 % ) fixed discount , subject to a conversion price floor of &#36; 10.875 per share and a conversion price cap of &#36; 33.8080 per share , below or above which the conversion rate remains fixed . |
| `text_8` | × 21 | × 22 | aag series a preferred stock embodies an unconditional obligation to transfer a variable number of shares based predominately on a fixed monetary amount known at inception , and , as such , it is not treated as equity of aag , but rather as a liability until such time that it is converted to aag common stock . |
| `text_9` | ✓ 4 | ✓ 5 | accordingly , american has reflected the amount of its claims satisfied through the issuance of the aag series a preferred stock as a liability included within the "bankruptcy settlement obligations" line on american 2019s consolidated balance sheets and will reflect such obligations as a liability until such time where they are satisfied through the issuance of aag common stock . |
| `text_10` | ✓ 3 | ✓ 3 | upon the satisfaction of these bankruptcy settlement obligations with aag common stock , the company will record an increase in additional paid-in capital through an intercompany equity transfer while derecognizing the related bankruptcy settlement obligation at that time . |
| `text_11` | × 22 | × 25 | as of february 19 , 2014 , approximately 107 million shares of aag series a preferred stock had been converted into an aggregate of 95 million shares of aag common stock . |
| `text_12` | ✓ 13 | ✓ 10 | the single-dip equity obligations , while outstanding , do not vote or participate in accordance with the terms of the plan . |
| `text_13` | ✓ 7 | ✓ 9 | these equity contract obligations , representing the amount of total single-dip unsecured creditor obligations not satisfied through the issuance of aag series a preferred stock at the effective date , represent an unconditional obligation to transfer a variable number of shares of aag common stock based predominantly on a fixed monetary amount known at inception , and , as such , are not treated as equity , but rather as liabilities until the 120 th day after emergence . |
| `text_14` | × 23 | ✓ 11 | at the 120 th day after emergence , aag will issue a variable amount of aag common stock necessary to satisfy the obligation amount at emergence , plus accrued dividends of 12% ( 12 % ) per annum , calculated daily , through the 120 th day after emergence , based on the volume weighted average price of the shares of aag common stock , at a 3.5% ( 3.5 % ) discount , as specified in the plan and subject to there being a sufficient number of shares remaining for issuance to unsecured creditors under the plan . |
| `text_15` | ✓ 8 | ✓ 4 | in exchange for employees' contributions to the successful reorganization of aag , including agreeing to reductions in pay and benefits , aag and american agreed in the plan to provide each employee group a deemed claim which was used to provide a distribution of a portion of the equity of the reorganized entity to those employees . |
| `text_16` | ✓ 11 | ✓ 2 | each employee group received a deemed claim amount based upon a fixed percentage of the distributions to be made to general unsecured claimholders . |
| `text_17` | ✓ 10 | ✓ 13 | the fair value based on the expected number of shares to be distributed to satisfy this deemed claim was approximately &#36; 1.7 billion . |
| `text_18` | ✓ 12 | × 17 | on the effective date , aag made an initial distribution of &#36; 595 million in common stock and american paid approximately &#36; 300 million in cash to cover payroll taxes related to the equity distribution . |
| `text_19` | × 14 | ✓ 6 | as of december 31 , 2013 , the remaining liability to certain american labor groups and employees of &#36; 849 million is based upon the estimated fair value of the shares of aag common stock expected to be issued in satisfaction of such obligation , measured as if the obligation were settled using the trading price of aag common stock at december 31 , 2013 . |
| `text_20` | × 24 | × 18 | increases in the trading price of aag common stock after december 31 , 2013 , could cause a decrease in the fair value measurement of the remaining obligation , and vice-versa . |
| `text_21` | × 25 | ✓ 8 | american will record this obligation at fair value primarily through the 120 th day after emergence , at which time the obligation will be materially settled. . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 26 | × 19 | aag series a preferred stock the aag series a preferred stock of &#36; 3329 is &#36; 3329 ; |
| `table_1` | ✓ 9 | × 15 | aag series a preferred stock the single-dip equity obligations of &#36; 3329 is 1246 ; |
| `table_2` ★ | ✓ 2 | ✓ 7 | aag series a preferred stock the labor-related deemed claim of &#36; 3329 is 849 ; |
| `table_3` ★ | ✓ 6 | × 16 | aag series a preferred stock the total of &#36; 3329 is &#36; 5424 ; |

</details>

[Back to contents](#contents)

<a id="case-14"></a>

## 14 · C · UNP/2010/page_21.pdf-1

> for the quarter ended december 312010 what was percent of the total number of shares purchased in november

Only MiniLM retained all marked items. Annual report `UNP/2010`, page `page_21.pdf`. Each method kept **7/14** items. FinQA marked **3** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_2` | × 8 | ✓ 1 | Source row 2 · Nov. 1 through Nov. 30 · 1,205,260 · 89.92 · 1,106,042 · 16,811,694 |
| `table_3` | ✓ 6 | ✓ 2 | Source row 3 · Dec. 1 through Dec. 31 · 1,133,106 · 92.59 · 875,000 · 15,936,694 |
| `table_4` | ✓ 2 | ✓ 4 | Source row 4 · Total · 3,063,816 · &#36;89.66 · 2,500,596 · N/A |

**First row of the original table** &lt;i&gt;Period&lt;/i&gt; · &lt;i&gt;Total Number ofSharesPurchased &#91;a&#93;&lt;/i&gt; · &lt;i&gt;AveragePrice PaidPer Share&lt;/i&gt; · &lt;i&gt;Total Number of SharesPurchased as Part of aPublicly Announced Planor Program &#91;b&#93;&lt;/i&gt; · &lt;i&gt;Maximum Number ofShares That May Yet&lt;/i&gt;&lt;i&gt;Be Purchased Under the Planor Program &#91;b&#93;&lt;/i&gt;

**Last text item before the table** `text_3` the following table presents common stock repurchases during each month for the fourth quarter of 2010 : period total number of shares purchased &#91;a&#93; average price paid per share total number of shares purchased as part of a publicly announced plan or program &#91;b&#93; maximum number of shares that may yet be purchased under the plan or program &#91;b&#93; .

**Manual audit notes**

- **Required figures or conditions** The question asks what fraction of the shares repurchased in the fourth quarter of 2010 were bought in November. The “Total Number of Shares Purchased” column [a] gives 1,205,260 ÷ 3,063,816 × 100% ≈ 39.3%.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient with alternative evidence.** The November row (`table_2`) ranked 8, outside the top 7. `text_3` confirms that the table lists fourth-quarter repurchases by month. The quarterly total (`table_4`) minus the October (`table_1`) and December (`table_3`) counts gives the exact November count of 1,205,260 shares.
- **MiniLM** **Sufficient without alternative evidence.** `table_2` and `table_4` give the numerator and denominator directly. All three marked items ranked in the top 7.
- **Explanation** TF-IDF retained only 2/3 of the marked items. The quarterly total and the counts for the other two months suffice to answer the question, although the automatic score records a miss.

<details>
<summary>Full page and items retained by each method (14 candidates)</summary>

**TF-IDF top 7 items** `text_3`, `table_4`, `table_0`, `text_4`, `text_1`, `table_3`, `table_1`

**MiniLM top 7 items** `table_2`, `table_3`, `text_3`, `table_4`, `text_4`, `table_1`, `text_5`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | × 12 | × 12 | five-year performance comparison 2013 the following graph provides an indicator of cumulative total shareholder returns for the corporation as compared to the peer group index ( described above ) , the dow jones , and the s&amp;p 500 . |
| `text_1` | ✓ 5 | × 10 | the graph assumes that the value of the investment in the common stock of union pacific corporation and each index was &#36; 100 on december 31 , 2005 and that all dividends were reinvested . |
| `text_2` | × 10 | × 8 | purchases of equity securities 2013 during 2010 , we repurchased 17556522 shares of our common stock at an average price of &#36; 75.51 . |
| `text_3` | ✓ 1 | ✓ 3 | the following table presents common stock repurchases during each month for the fourth quarter of 2010 : period total number of shares purchased &#91;a&#93; average price paid per share total number of shares purchased as part of a publicly announced plan or program &#91;b&#93; maximum number of shares that may yet be purchased under the plan or program &#91;b&#93; . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 | Original column 4 | Original column 5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 3 | × 9 | &lt;i&gt;Period&lt;/i&gt; | &lt;i&gt;Total Number ofSharesPurchased &#91;a&#93;&lt;/i&gt; | &lt;i&gt;AveragePrice PaidPer Share&lt;/i&gt; | &lt;i&gt;Total Number of SharesPurchased as Part of aPublicly Announced Planor Program &#91;b&#93;&lt;/i&gt; | &lt;i&gt;Maximum Number ofShares That May Yet&lt;/i&gt;&lt;i&gt;Be Purchased Under the Planor Program &#91;b&#93;&lt;/i&gt; |
| 1 | `table_1` | ✓ 7 | ✓ 6 | Oct. 1 through Oct. 31 | 725,450 | 84.65 | 519,554 | 17,917,736 |
| 2 | `table_2` ★ | × 8 | ✓ 1 | Nov. 1 through Nov. 30 | 1,205,260 | 89.92 | 1,106,042 | 16,811,694 |
| 3 | `table_3` ★ | ✓ 6 | ✓ 2 | Dec. 1 through Dec. 31 | 1,133,106 | 92.59 | 875,000 | 15,936,694 |
| 4 | `table_4` ★ | ✓ 2 | ✓ 4 | Total | 3,063,816 | &#36;89.66 | 2,500,596 | N/A |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_4` | ✓ 4 | ✓ 5 | &#91;a&#93; total number of shares purchased during the quarter includes approximately 563220 shares delivered or attested to upc by employees to pay stock option exercise prices , satisfy excess tax withholding obligations for stock option exercises or vesting of retention units , and pay withholding obligations for vesting of retention shares . |
| `text_5` | × 9 | ✓ 7 | &#91;b&#93; on may 1 , 2008 , our board of directors authorized us to repurchase up to 40 million shares of our common stock through march 31 , 2011 . |
| `text_6` | × 13 | × 13 | we may make these repurchases on the open market or through other transactions . |
| `text_7` | × 14 | × 14 | our management has sole discretion with respect to determining the timing and amount of these transactions . |
| `text_8` | × 11 | × 11 | on february 3 , 2011 , our board of directors authorized us to repurchase up to 40 million additional shares of our common stock under a new program effective from april 1 , 2011 through march 31 , 2014. . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 3 | × 9 | period the period of total number ofsharespurchased &#91;a&#93; is total number ofsharespurchased &#91;a&#93; ; the period of averageprice paidper share is averageprice paidper share ; the period of total number of sharespurchased as part of apublicly announced planor program &#91;b&#93; is total number of sharespurchased as part of apublicly announced planor program &#91;b&#93; ; the period of maximum number ofshares that may yetbe purchased under the planor program &#91;b&#93; is maximum number ofshares that may yetbe purchased under the planor program &#91;b&#93; ; |
| `table_1` | ✓ 7 | ✓ 6 | period the oct . 1 through oct . 31 of total number ofsharespurchased &#91;a&#93; is 725450 ; the oct . 1 through oct . 31 of averageprice paidper share is 84.65 ; the oct . 1 through oct . 31 of total number of sharespurchased as part of apublicly announced planor program &#91;b&#93; is 519554 ; the oct . 1 through oct . 31 of maximum number ofshares that may yetbe purchased under the planor program &#91;b&#93; is 17917736 ; |
| `table_2` ★ | × 8 | ✓ 1 | period the nov . 1 through nov . 30 of total number ofsharespurchased &#91;a&#93; is 1205260 ; the nov . 1 through nov . 30 of averageprice paidper share is 89.92 ; the nov . 1 through nov . 30 of total number of sharespurchased as part of apublicly announced planor program &#91;b&#93; is 1106042 ; the nov . 1 through nov . 30 of maximum number ofshares that may yetbe purchased under the planor program &#91;b&#93; is 16811694 ; |
| `table_3` ★ | ✓ 6 | ✓ 2 | period the dec . 1 through dec . 31 of total number ofsharespurchased &#91;a&#93; is 1133106 ; the dec . 1 through dec . 31 of averageprice paidper share is 92.59 ; the dec . 1 through dec . 31 of total number of sharespurchased as part of apublicly announced planor program &#91;b&#93; is 875000 ; the dec . 1 through dec . 31 of maximum number ofshares that may yetbe purchased under the planor program &#91;b&#93; is 15936694 ; |
| `table_4` ★ | ✓ 2 | ✓ 4 | period the total of total number ofsharespurchased &#91;a&#93; is 3063816 ; the total of averageprice paidper share is &#36; 89.66 ; the total of total number of sharespurchased as part of apublicly announced planor program &#91;b&#93; is 2500596 ; the total of maximum number ofshares that may yetbe purchased under the planor program &#91;b&#93; is n/a ; |

</details>

[Back to contents](#contents)

<a id="case-15"></a>

## 15 · C · AAPL/2006/page_131.pdf-1

> if mr . oppenheimer's rsus vest , how many total shares would he then have?

Only MiniLM retained all marked items. Annual report `AAPL/2006`, page `page_131.pdf`. Each method kept **39/79** items. FinQA marked **2** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_9` | ✓ 5 | ✓ 9 | Source row 10 · Peter Oppenheimer · 149,768 · (11) · &#42; |
| `text_63` | × 65 | ✓ 13 | ( 11 ) excludes 450000 unvested restricted stock units . |

**First row of the original table** Name of Beneficial Owner · Shares of Common Stock Beneficially Owned(1) · Percent of Common Stock Outstanding

**Second row of the original table** Fidelity Investments · 57,162,311 · (2) · 6.65%

For ranking, the first two source rows (0 and 1) are combined into `table_0`. From `table_1` onward, the source row number is the candidate number plus one.

**Last text item before the table** `text_0` security ownership of 5% ( 5 % ) holders , directors , nominees and executive officers name of beneficial owner shares of common stock beneficially owned ( 1 ) percent of common stock outstanding .

**Manual audit notes**

- **Required figures or conditions** In 2006, the company reported that Oppenheimer beneficially owned 149,768 shares (`table_9`). Footnote (11) states that this excludes 450,000 unvested restricted stock units (RSUs) (`text_63`). If they all vest as the question assumes, the total is 599,768 shares.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Partial answer only.** Among the top 39 items, the holdings row ranked 5. It cites footnote (11), whose text ranked 65. `text_41` explains that the count excludes RSUs vesting after 60 days, but gives no count for Oppenheimer. The retained items cannot establish the missing 450,000.
- **MiniLM** **Sufficient to answer.** The holdings row ranked 9 and footnote (11) ranked 13. The footnote number links both counts to the same person. The total of 149,768 + 450,000 = 599,768 shares agrees with the written answer and the program.
- **Explanation** The calculation requires linking one person's holdings in the table to the corresponding footnote. TF-IDF retained the footnote number but missed the only text giving his RSU count.

<details>
<summary>Full page and items retained by each method (79 candidates)</summary>

**TF-IDF top 39 items** `text_50`, `text_48`, `text_53`, `text_58`, `table_9`, `text_56`, `text_54`, `text_41`, `text_60`, `text_61`, `text_0`, `text_40`, `text_1`, `text_2`, `text_3`, `text_4`, `text_5`, `text_6`, `text_7`, `text_8`, `text_9`, `text_10`, `text_11`, `text_12`, `text_13`, `text_14`, `text_15`, `text_16`, `text_17`, `text_18`, `text_19`, `text_20`, `text_21`, `text_22`, `text_23`, `text_24`, `text_25`, `text_26`, `text_27`

**MiniLM top 39 items** `text_53`, `text_50`, `text_58`, `text_56`, `text_48`, `text_61`, `text_54`, `text_60`, `table_9`, `text_64`, `text_52`, `text_0`, `text_63`, `table_8`, `table_2`, `text_40`, `text_59`, `table_11`, `table_6`, `text_41`, `table_13`, `text_62`, `table_5`, `table_7`, `table_10`, `table_12`, `table_1`, `text_57`, `table_4`, `text_42`, `table_3`, `text_55`, `table_0`, `text_46`, `text_43`, `text_51`, `text_49`, `text_44`, `text_1`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 11 | ✓ 12 | security ownership of 5% ( 5 % ) holders , directors , nominees and executive officers name of beneficial owner shares of common stock beneficially owned ( 1 ) percent of common stock outstanding . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 | Original column 4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 67 | ✓ 33 | Name of Beneficial Owner | Shares of Common Stock Beneficially Owned(1) | Percent of Common Stock Outstanding |  |
| 1 | `table_0` | × 67 | ✓ 33 | Fidelity Investments | 57,162,311 | (2) | 6.65% |
| 2 | `table_1` | × 68 | ✓ 27 | AllianceBernstein LP | 48,637,731 | (3) | 5.66% |
| 3 | `table_2` | × 69 | ✓ 15 | Steven P. Jobs | 5,546,451 | (4) | &#42; |
| 4 | `table_3` | × 70 | ✓ 31 | William V. Campbell | 221,004 | (5) | &#42; |
| 5 | `table_4` | × 71 | ✓ 29 | Timothy D. Cook | 12,597 | (6) | &#42; |
| 6 | `table_5` | × 72 | ✓ 23 | Millard S. Drexler | 220,000 | (7) | &#42; |
| 7 | `table_6` | × 73 | ✓ 19 | Albert A. Gore, Jr. | 60,000 | (8) | &#42; |
| 8 | `table_7` | × 74 | ✓ 24 | Ronald B. Johnson | 2,049,890 | (9) | &#42; |
| 9 | `table_8` | × 75 | ✓ 14 | Arthur D. Levinson | 362,400 | (10) | &#42; |
| 10 | `table_9` ★ | ✓ 5 | ✓ 9 | Peter Oppenheimer | 149,768 | (11) | &#42; |
| 11 | `table_10` | × 76 | ✓ 25 | Philip W. Schiller | 256 | (12) | &#42; |
| 12 | `table_11` | × 77 | ✓ 18 | Eric E. Schmidt | 12,284 | (13) | &#42; |
| 13 | `table_12` | × 78 | ✓ 26 | Jerome B. York | 80,000 | (14) | &#42; |
| 14 | `table_13` | × 79 | ✓ 21 | All current executive officers and directors as a group (15 persons) | 9,378,423 | (15) | 1.09% |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_1` | ✓ 13 | ✓ 39 | all current executive officers and directors as a group ( 15 persons ) . |
| `text_2` | ✓ 14 | × 42 | . |
| `text_3` | ✓ 15 | × 43 | . |
| `text_4` | ✓ 16 | × 44 | . |
| `text_5` | ✓ 17 | × 45 | . |
| `text_6` | ✓ 18 | × 46 | . |
| `text_7` | ✓ 19 | × 47 | . |
| `text_8` | ✓ 20 | × 48 | . |
| `text_9` | ✓ 21 | × 49 | . |
| `text_10` | ✓ 22 | × 50 | . |
| `text_11` | ✓ 23 | × 51 | . |
| `text_12` | ✓ 24 | × 52 | . |
| `text_13` | ✓ 25 | × 53 | . |
| `text_14` | ✓ 26 | × 54 | . |
| `text_15` | ✓ 27 | × 55 | . |
| `text_16` | ✓ 28 | × 56 | . |
| `text_17` | ✓ 29 | × 57 | . |
| `text_18` | ✓ 30 | × 58 | . |
| `text_19` | ✓ 31 | × 59 | . |
| `text_20` | ✓ 32 | × 60 | . |
| `text_21` | ✓ 33 | × 61 | . |
| `text_22` | ✓ 34 | × 62 | . |
| `text_23` | ✓ 35 | × 63 | . |
| `text_24` | ✓ 36 | × 64 | . |
| `text_25` | ✓ 37 | × 65 | . |
| `text_26` | ✓ 38 | × 66 | . |
| `text_27` | ✓ 39 | × 67 | . |
| `text_28` | × 40 | × 68 | . |
| `text_29` | × 41 | × 69 | . |
| `text_30` | × 42 | × 70 | . |
| `text_31` | × 43 | × 71 | . |
| `text_32` | × 44 | × 72 | . |
| `text_33` | × 45 | × 73 | . |
| `text_34` | × 46 | × 74 | . |
| `text_35` | × 47 | × 75 | . |
| `text_36` | × 48 | × 76 | . |
| `text_37` | × 49 | × 77 | . |
| `text_38` | × 50 | × 78 | . |
| `text_39` | × 51 | × 79 | . |
| `text_40` | ✓ 12 | ✓ 16 | 9378423 ( 15 ) 1.09% ( 1.09 % ) ( 1 ) represents shares of common stock held and/or options held by such individuals that were exercisable at the table date or within 60 days thereafter . |
| `text_41` | ✓ 8 | ✓ 20 | this does not include options or restricted stock units that vest after 60 days . |
| `text_42` | × 52 | ✓ 30 | the share numbers have been adjusted to reflect the company 2019s two-for-one stock split in february 2005 . |
| `text_43` | × 53 | ✓ 35 | ( 2 ) based on a form 13g/a filed february 14 , 2005 by fmr corp . |
| `text_44` | × 54 | ✓ 38 | fmr corp . |
| `text_45` | × 55 | × 41 | lists its address as 82 devonshire street , boston , ma 02109 , in such filing . |
| `text_46` | × 56 | ✓ 34 | ( 3 ) based on a form 13f filed january 25 , 2006 , by barclays global investors . |
| `text_47` | × 57 | × 40 | barclays global investors lists its address as 45 fremont street , san francisco , ca 94105 . |
| `text_48` | ✓ 2 | ✓ 5 | ( 4 ) includes 120000 shares of common stock that mr . |
| `text_49` | × 58 | ✓ 37 | jobs has the right to acquire by exercise of stock options . |
| `text_50` | ✓ 1 | ✓ 2 | ( 5 ) includes 220000 shares of common stock that mr . |
| `text_51` | × 59 | ✓ 36 | campbell has the right to acquire by exercise of stock options . |
| `text_52` | × 60 | ✓ 11 | ( 6 ) excludes 600000 unvested restricted stock units . |
| `text_53` | ✓ 3 | ✓ 1 | ( 7 ) includes 40000 shares of common stock that mr . |
| `text_54` | ✓ 7 | ✓ 7 | drexler holds indirectly and 180000 shares of common stock that mr . |
| `text_55` | × 61 | ✓ 32 | drexler has the right to acquire by exercise of stock options . |
| `text_56` | ✓ 6 | ✓ 4 | ( 8 ) consists of 60000 shares of common stock that mr . |
| `text_57` | × 62 | ✓ 28 | gore has the right to acquire by exercise of stock options . |
| `text_58` | ✓ 4 | ✓ 3 | ( 9 ) includes 1900000 shares of common stock that mr . |
| `text_59` | × 63 | ✓ 17 | johnson has the right to acquire by exercise of stock options and excludes 450000 unvested restricted stock units . |
| `text_60` | ✓ 9 | ✓ 8 | ( 10 ) includes 2000 shares of common stock that dr . |
| `text_61` | ✓ 10 | ✓ 6 | levinson holds indirectly and 100000 shares of common stock that dr . |
| `text_62` | × 64 | ✓ 22 | levinson has the right to acquire by exercise of stock options . |
| `text_63` ★ | × 65 | ✓ 13 | ( 11 ) excludes 450000 unvested restricted stock units . |
| `text_64` | × 66 | ✓ 10 | ( 12 ) excludes 400000 unvested restricted stock units. . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 67 | ✓ 33 | name of beneficial owner fidelity investments the name of beneficial owner fidelity investments of name of beneficial owner 57162311 is name of beneficial owner 57162311 ; the name of beneficial owner fidelity investments of -2 ( 2 ) is -2 ( 2 ) ; the name of beneficial owner fidelity investments of 6.65% ( 6.65 % ) is 6.65% ( 6.65 % ) ; |
| `table_1` | × 68 | ✓ 27 | name of beneficial owner fidelity investments the alliancebernstein lp of name of beneficial owner 57162311 is 48637731 ; the alliancebernstein lp of -2 ( 2 ) is -3 ( 3 ) ; the alliancebernstein lp of 6.65% ( 6.65 % ) is 5.66% ( 5.66 % ) ; |
| `table_2` | × 69 | ✓ 15 | name of beneficial owner fidelity investments the steven p . jobs of name of beneficial owner 57162311 is 5546451 ; the steven p . jobs of -2 ( 2 ) is -4 ( 4 ) ; the steven p . jobs of 6.65% ( 6.65 % ) is &#42; ; |
| `table_3` | × 70 | ✓ 31 | name of beneficial owner fidelity investments the william v . campbell of name of beneficial owner 57162311 is 221004 ; the william v . campbell of -2 ( 2 ) is -5 ( 5 ) ; the william v . campbell of 6.65% ( 6.65 % ) is &#42; ; |
| `table_4` | × 71 | ✓ 29 | name of beneficial owner fidelity investments the timothy d . cook of name of beneficial owner 57162311 is 12597 ; the timothy d . cook of -2 ( 2 ) is -6 ( 6 ) ; the timothy d . cook of 6.65% ( 6.65 % ) is &#42; ; |
| `table_5` | × 72 | ✓ 23 | name of beneficial owner fidelity investments the millard s . drexler of name of beneficial owner 57162311 is 220000 ; the millard s . drexler of -2 ( 2 ) is -7 ( 7 ) ; the millard s . drexler of 6.65% ( 6.65 % ) is &#42; ; |
| `table_6` | × 73 | ✓ 19 | name of beneficial owner fidelity investments the albert a . gore jr . of name of beneficial owner 57162311 is 60000 ; the albert a . gore jr . of -2 ( 2 ) is -8 ( 8 ) ; the albert a . gore jr . of 6.65% ( 6.65 % ) is &#42; ; |
| `table_7` | × 74 | ✓ 24 | name of beneficial owner fidelity investments the ronald b . johnson of name of beneficial owner 57162311 is 2049890 ; the ronald b . johnson of -2 ( 2 ) is -9 ( 9 ) ; the ronald b . johnson of 6.65% ( 6.65 % ) is &#42; ; |
| `table_8` | × 75 | ✓ 14 | name of beneficial owner fidelity investments the arthur d . levinson of name of beneficial owner 57162311 is 362400 ; the arthur d . levinson of -2 ( 2 ) is -10 ( 10 ) ; the arthur d . levinson of 6.65% ( 6.65 % ) is &#42; ; |
| `table_9` ★ | ✓ 5 | ✓ 9 | name of beneficial owner fidelity investments the peter oppenheimer of name of beneficial owner 57162311 is 149768 ; the peter oppenheimer of -2 ( 2 ) is -11 ( 11 ) ; the peter oppenheimer of 6.65% ( 6.65 % ) is &#42; ; |
| `table_10` | × 76 | ✓ 25 | name of beneficial owner fidelity investments the philip w . schiller of name of beneficial owner 57162311 is 256 ; the philip w . schiller of -2 ( 2 ) is -12 ( 12 ) ; the philip w . schiller of 6.65% ( 6.65 % ) is &#42; ; |
| `table_11` | × 77 | ✓ 18 | name of beneficial owner fidelity investments the eric e . schmidt of name of beneficial owner 57162311 is 12284 ; the eric e . schmidt of -2 ( 2 ) is -13 ( 13 ) ; the eric e . schmidt of 6.65% ( 6.65 % ) is &#42; ; |
| `table_12` | × 78 | ✓ 26 | name of beneficial owner fidelity investments the jerome b . york of name of beneficial owner 57162311 is 80000 ; the jerome b . york of -2 ( 2 ) is -14 ( 14 ) ; the jerome b . york of 6.65% ( 6.65 % ) is &#42; ; |
| `table_13` | × 79 | ✓ 21 | name of beneficial owner fidelity investments the all current executive officers and directors as a group ( 15 persons ) of name of beneficial owner 57162311 is 9378423 ; the all current executive officers and directors as a group ( 15 persons ) of -2 ( 2 ) is -15 ( 15 ) ; the all current executive officers and directors as a group ( 15 persons ) of 6.65% ( 6.65 % ) is 1.09% ( 1.09 % ) ; |

</details>

[Back to contents](#contents)

<a id="case-16"></a>

## 16 · C · DVN/2018/page_35.pdf-3

> what is the percentage increase in total expense from 2017 to 2018?

Only MiniLM retained all marked items. Annual report `DVN/2018`, page `page_35.pdf`. Each method kept **10/20** items. FinQA marked **2** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_3` | ✓ 1 | ✓ 1 | Source row 3 · Total expense · &#36;156 · &#36;15 |
| `text_2` | × 11 | ✓ 10 | income taxes . |

**First row of the original table** [empty] · 2018 · 2017

**Last text item before the table** `text_2` ★ income taxes .

**Manual audit notes**

- **Required figures or conditions** In the income tax table, `table_3` reports 2017 expense of 15 and 2018 expense of 156 in the same dollar units. The increase was (156 − 15) ÷ 15 × 100% = 940%, consistent with both the FinQA program and the written answer.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient to answer.** Among the top 10 items, the total expense row ranked 1 and includes both years. The marked heading (`text_2`) ranked 11. `table_1`, `table_2`, and `table_4` (ranks 3, 4, and 5) list current expense, deferred expense, and the effective income tax rate, respectively. These rows establish the income tax context.
- **MiniLM** **Sufficient to answer.** The total expense row ranked 1 and the income tax heading (`text_2`) ranked 10. The increase can be calculated directly using 2017 as the base year.
- **Explanation** TF-IDF missed the section heading but retained both years' figures in the total expense row. Nearby rows confirm that the figures refer to income taxes.

<details>
<summary>Full page and items retained by each method (20 candidates)</summary>

**TF-IDF top 10 items** `table_3`, `table_0`, `table_1`, `table_2`, `table_4`, `text_0`, `text_8`, `text_9`, `text_14`, `text_1`

**MiniLM top 10 items** `table_3`, `table_1`, `table_2`, `table_4`, `text_14`, `text_9`, `table_0`, `text_12`, `text_8`, `text_2`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 6 | × 11 | the remaining change in other expense was driven primarily by changes on foreign currency exchange instruments as further discussed in note 7 in 201citem 8 . |
| `text_1` | ✓ 10 | × 13 | financial statements and supplementary data 201d of this report . |
| `text_2` ★ | × 11 | ✓ 10 | income taxes . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 2 | ✓ 7 | [empty] | 2018 | 2017 |
| 1 | `table_1` | ✓ 3 | ✓ 2 | Current expense (benefit) | &#36;(70) | &#36;112 |
| 2 | `table_2` | ✓ 4 | ✓ 3 | Deferred expense (benefit) | 226 | (97) |
| 3 | `table_3` ★ | ✓ 1 | ✓ 1 | Total expense | &#36;156 | &#36;15 |
| 4 | `table_4` | ✓ 5 | ✓ 4 | Effective income tax rate | 17% | 2% |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_3` | × 12 | × 16 | for discussion on income taxes , see note 8 in 201citem 8 . |
| `text_4` | × 13 | × 14 | financial statements and supplementary data 201d of this report . |
| `text_5` | × 14 | × 15 | discontinued operations discontinued operations net earnings increased primarily due to the gain on the sale of our aggregate ownership interests in enlink and the general partner of &#36; 2.6 billion ( &#36; 2.2 billion after-tax ) . |
| `text_6` | × 15 | × 20 | for discussion on discontinued operations , see note 19 in 201citem 8 . |
| `text_7` | × 16 | × 12 | financial statements and supplementary data 201d of this report 201d of this report . |
| `text_8` | ✓ 7 | ✓ 9 | results of operations 2013 2017 vs . |
| `text_9` | ✓ 8 | ✓ 6 | 2016 the graph below shows the change in net earnings from 2016 to 2017 . |
| `text_10` | × 17 | × 18 | the material changes are further discussed by category on the following pages . |
| `text_11` | × 18 | × 19 | to facilitate the review , these numbers are being presented before consideration of earnings attributable to noncontrolling interests . |
| `text_12` | × 19 | ✓ 8 | &#36; 1308 ( &#36; 165 ) ( &#36; 4 ) &#36; 1 &#36; 63 &#36; 400 ( &#36; 397 ) &#36; 126 &#36; 1204 ( &#36; 1458 ) &#36; 1078 2016 upstream operations marketing operations exploration expenses dd&amp;a g&amp;a financing costs , net other ( 1 ) income discontinued operations net earnings ( 1 ) other in the table above includes asset impairments , asset dispositions , restructuring and transaction costs and other expenses . |
| `text_13` | × 20 | × 17 | the graph below presents the drivers of the upstream operations change presented above , with additional details and discussion of the drivers following the graph . |
| `text_14` | ✓ 9 | ✓ 5 | ( &#36; 427 ) ( &#36; 427 ) &#36; 1395&#36; 1 395 &#36; 2176&#36; 2 176 &#36; 3484 2016 production volumes field prices hedging 2017 upstream operations expenses . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 2 | ✓ 7 | the of 2018 is 2018 ; the of 2017 is 2017 ; |
| `table_1` | ✓ 3 | ✓ 2 | the current expense ( benefit ) of 2018 is &#36; -70 ( 70 ) ; the current expense ( benefit ) of 2017 is &#36; 112 ; |
| `table_2` | ✓ 4 | ✓ 3 | the deferred expense ( benefit ) of 2018 is 226 ; the deferred expense ( benefit ) of 2017 is -97 ( 97 ) ; |
| `table_3` ★ | ✓ 1 | ✓ 1 | the total expense of 2018 is &#36; 156 ; the total expense of 2017 is &#36; 15 ; |
| `table_4` | ✓ 5 | ✓ 4 | the effective income tax rate of 2018 is 17% ( 17 % ) ; the effective income tax rate of 2017 is 2% ( 2 % ) ; |

</details>

[Back to contents](#contents)

<a id="case-17"></a>

## 17 · C · PKG/2005/page_74.pdf-4

> total purchase commitments over the next two years are what ( in thousands ) ?&#92;&#92;n&#92;&#92;n&#92;&#92;n

Only MiniLM retained all marked items. Annual report `PKG/2005`, page `page_74.pdf`. Each method kept **17/34** items. FinQA marked **1** item.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_1` | × 34 | ✓ 5 | Source row 1 · 2007 · 1,364 |

**First row of the original table** 2006 · &#36;2,408

**Last text item before the table** `text_2` total purchase commitments over the next two years are as follows : ( in thousands ) .

**Manual audit notes**

- **Required figures or conditions** At the end of 2005, purchase commitments for 2006 and 2007 were 2,408 and 1,364, respectively, for a total of 3,772, all in thousands of dollars. `text_2` specifies the period and units. In the original table, `table_0` and `table_1` give the annual amounts and `table_2` gives the total.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient with alternative evidence.** The only marked item (`table_1`) ranked 34, outside the top 17. The total row (`table_2`) ranked 3 and gives 3,772 directly. `text_2` ranked 1 and confirms that the figure covers two years of purchase commitments in thousands of dollars.
- **MiniLM** **Sufficient to answer.** `table_1` ranked 5 and the text used to rank it also includes the 2006 amount of 2,408. MiniLM retained the 2006 row (rank 6), the total (rank 4), and the units (rank 1). Adding the annual amounts or reading the total gives 3,772 in thousands of dollars.
- **Explanation** FinQA adds the annual amounts. Both methods also retained the total row, which gives the answer directly.

<details>
<summary>Full page and items retained by each method (34 candidates)</summary>

**TF-IDF top 17 items** `text_2`, `text_1`, `table_2`, `text_3`, `text_4`, `text_0`, `text_5`, `text_6`, `text_7`, `text_8`, `text_9`, `text_10`, `text_11`, `text_12`, `text_13`, `text_14`, `text_15`

**MiniLM top 17 items** `text_2`, `text_1`, `text_4`, `table_2`, `table_1`, `table_0`, `text_0`, `text_3`, `text_24`, `text_29`, `text_18`, `text_25`, `text_17`, `text_30`, `text_28`, `text_22`, `text_19`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 6 | ✓ 7 | packaging corporation of america notes to consolidated financial statements ( continued ) december 31 , 2005 10 . |
| `text_1` | ✓ 2 | ✓ 2 | commitments and contingencies ( continued ) purchase commitments the company has entered into various purchase agreements to buy minimum amounts of energy over periods ranging from one to two years at fixed prices . |
| `text_2` | ✓ 1 | ✓ 1 | total purchase commitments over the next two years are as follows : ( in thousands ) . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 |
| --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 33 | ✓ 6 | 2006 | &#36;2,408 |
| 1 | `table_1` ★ | × 34 | ✓ 5 | 2007 | 1,364 |
| 2 | `table_2` | ✓ 3 | ✓ 4 | Total | &#36;3,772 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_3` | ✓ 4 | ✓ 8 | these purchase agreements are not marked to market . |
| `text_4` | ✓ 5 | ✓ 3 | the company purchased &#36; 12.8 million during the year ended december 31 , 2005 , &#36; 17.6 million during the year ended december 31 , 2004 , and &#36; 19.3 million during the year ended december 31 , 2003 under these purchase agreements . |
| `text_5` | ✓ 7 | × 33 | litigation on may 14 , 1999 , pca was named as a defendant in two consolidated class action complaints which alleged a civil violation of section 1 of the sherman act . |
| `text_6` | ✓ 8 | × 18 | the suits , then captioned winoff industries , inc . |
| `text_7` | ✓ 9 | × 31 | v . |
| `text_8` | ✓ 10 | × 21 | stone container corporation , mdl no . |
| `text_9` | ✓ 11 | × 29 | 1261 ( e.d . |
| `text_10` | ✓ 12 | × 24 | pa. ) and general refractories co . |
| `text_11` | ✓ 13 | × 32 | v . |
| `text_12` | ✓ 14 | × 26 | gaylord container corporation , mdl no . |
| `text_13` | ✓ 15 | × 30 | 1261 ( e.d . |
| `text_14` | ✓ 16 | × 20 | pa. ) , name pca as a defendant based solely on the allegation that pca is successor to the interests of tenneco packaging inc . |
| `text_15` | ✓ 17 | × 23 | and tenneco inc. , both of which were also named as defendants in the suits , along with nine other linerboard and corrugated sheet manufacturers . |
| `text_16` | × 18 | × 25 | the complaints allege that the defendants , during the period october 1 , 1993 through november 30 , 1995 , conspired to limit the supply of linerboard , and that the purpose and effect of the alleged conspiracy was to artificially increase prices of corrugated containers and corrugated sheets , respectively . |
| `text_17` | × 19 | ✓ 13 | on november 3 , 2003 , pactiv ( formerly known as tenneco packaging ) , tenneco and pca entered into an agreement to settle the class action lawsuits . |
| `text_18` | × 20 | ✓ 11 | the settlement agreement provided for a full release of all claims against pca as a result of the class action lawsuits and was approved by the court in an opinion issued on april 21 , 2004 . |
| `text_19` | × 21 | ✓ 17 | approximately 160 plaintiffs opted out of the class and together filed about ten direct action complaints in various federal courts across the country . |
| `text_20` | × 22 | × 27 | all of the opt-out complaints make allegations against the defendants , including pca , substantially similar to those made in the class actions . |
| `text_21` | × 23 | × 28 | the settlement agreement does not cover these direct action cases . |
| `text_22` | × 24 | ✓ 16 | these actions have almost all been consolidated as in re linerboard , mdl 1261 ( e.d . |
| `text_23` | × 25 | × 19 | pa. ) for pretrial purposes . |
| `text_24` | × 26 | ✓ 9 | pactiv , tenneco and pca have reached an agreement to settle all of the opt-out cases . |
| `text_25` | × 27 | ✓ 12 | these agreements provide for a full release of all claims against pca as a result of litigation . |
| `text_26` | × 28 | × 34 | pca has made no payments to the plaintiffs as a result of the settlement of any of the opt-out suits . |
| `text_27` | × 29 | × 22 | as of the date of this filing , we believe it is not reasonably possible that the outcome of any pending litigation related to these matters will have a material adverse effect on our financial position , results of operations or cash flows . |
| `text_28` | × 30 | ✓ 15 | pca is also party to various legal actions arising in the ordinary course of business . |
| `text_29` | × 31 | ✓ 10 | these legal actions cover a broad variety of claims spanning our entire business . |
| `text_30` | × 32 | ✓ 14 | as of the date of this filing , we believe it is . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 33 | ✓ 6 | 2006 the 2006 of &#36; 2408 is &#36; 2408 ; |
| `table_1` ★ | × 34 | ✓ 5 | 2006 the 2007 of &#36; 2408 is 1364 ; |
| `table_2` | ✓ 3 | ✓ 4 | 2006 the total of &#36; 2408 is &#36; 3772 ; |

</details>

[Back to contents](#contents)

<a id="case-18"></a>

## 18 · C · MSI/2012/page_87.pdf-3

> in 2011 what was the average share price applicable to the employee purchases of 2.2 millions

Only MiniLM retained all marked items. Annual report `MSI/2012`, page `page_87.pdf`. Each method kept **16/33** items. FinQA marked **1** item.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `text_17` | × 17 | ✓ 1 | for the years ended december 31 , 2012 , 2011 and 2010 , employees purchased 1.4 million , 2.2 million and 2.7 million shares , respectively , at purchase prices of &#36; 34.52 and &#36; 42.96 , &#36; 30.56 and &#36; 35.61 , and &#36; 41.79 and &#36; 42.00 , respectively . |

**First row of the original table** [empty] · 2012 · 2011 · 2010

**Last text item before the table** `text_19` the weighted-average estimated fair value of employee stock options granted during 2012 , 2011 and 2010 was &#36; 9.60 , &#36; 13.25 and &#36; 21.43 , respectively , using the following weighted-average assumptions: .

**Manual audit notes**

- **Required figures or conditions** `text_17` links the 2011 purchase of 2.2 million shares to prices of USD 30.56 and USD 35.61 per share. FinQA takes the simple average, (30.56 + 35.61) ÷ 2 = 33.085 dollars per share. A weighted average for the 2.2 million shares would require the number of shares bought in each purchase period.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Insufficient to calculate the answer. No alternative evidence was found.** The only marked item (`text_17`) ranked 17, outside the top 16. `text_15` (rank 3) gives only the pricing rule of 85% of market value. `text_19` (rank 1) reports USD 13.25 as the estimated fair value of options granted in 2011. Neither item supplies the purchase prices.
- **MiniLM** **Sufficient for FinQA's simple average.** `text_17` ranked 1 and gives both prices directly. The result agrees with the written answer and the program. `text_16` describes the two purchase periods, but the excerpt omits the number of shares bought in each period.
- **Explanation** Both prices appear in a single sentence just beyond the TF-IDF cutoff. MiniLM retained enough to reproduce FinQA's answer, but the weights for the actual average price per share remain unavailable.

<details>
<summary>Full page and items retained by each method (33 candidates)</summary>

**TF-IDF top 16 items** `text_19`, `text_25`, `text_15`, `table_0`, `text_22`, `text_9`, `text_10`, `text_21`, `text_18`, `table_3`, `table_4`, `table_2`, `text_13`, `table_1`, `text_3`, `text_5`

**MiniLM top 16 items** `text_17`, `text_15`, `text_19`, `text_13`, `text_5`, `text_14`, `text_18`, `table_1`, `table_3`, `text_3`, `text_10`, `text_9`, `text_16`, `text_2`, `text_26`, `text_25`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | × 18 | × 30 | defined contribution plan the company and certain subsidiaries have various defined contribution plans , in which all eligible employees may participate . |
| `text_1` | × 19 | × 20 | in the u.s. , the 401 ( k ) plan is a contributory plan . |
| `text_2` | × 20 | ✓ 14 | matching contributions are based upon the amount of the employees 2019 contributions . |
| `text_3` | ✓ 15 | ✓ 10 | after temporarily suspending all matching contributions , effective july 1 , 2010 , the company reinstated matching contributions and provides a dollar for dollar ( 100% ( 100 % ) ) match on the first 4% ( 4 % ) of employee contributions . |
| `text_4` | × 21 | × 18 | the maximum matching contribution for 2010 was pro-rated to account for the number of months remaining after the reinstatement . |
| `text_5` | ✓ 16 | ✓ 5 | the company 2019s expenses for material defined contribution plans for the years ended december 31 , 2012 , 2011 and 2010 were &#36; 42 million , &#36; 48 million and &#36; 23 million , respectively . |
| `text_6` | × 22 | × 24 | beginning january 1 , 2012 , the company may make an additional discretionary 401 ( k ) plan matching contribution to eligible employees . |
| `text_7` | × 23 | × 21 | for the year ended december 31 , 2012 , the company made no discretionary matching contributions . |
| `text_8` | × 24 | × 29 | 8 . |
| `text_9` | ✓ 6 | ✓ 12 | share-based compensation plans and other incentive plans stock options , stock appreciation rights and employee stock purchase plan the company grants options to acquire shares of common stock to certain employees and to existing option holders of acquired companies in connection with the merging of option plans following an acquisition . |
| `text_10` | ✓ 7 | ✓ 11 | each option granted and stock appreciation right has an exercise price of no less than 100% ( 100 % ) of the fair market value of the common stock on the date of the grant . |
| `text_11` | × 25 | × 32 | the awards have a contractual life of five to ten years and vest over two to four years . |
| `text_12` | × 26 | × 25 | stock options and stock appreciation rights assumed or replaced with comparable stock options or stock appreciation rights in conjunction with a change in control of the company only become exercisable if the holder is also involuntarily terminated ( for a reason other than cause ) or quits for good reason within 24 months of a change in control . |
| `text_13` | ✓ 13 | ✓ 4 | the employee stock purchase plan allows eligible participants to purchase shares of the company 2019s common stock through payroll deductions of up to 20% ( 20 % ) of eligible compensation on an after-tax basis . |
| `text_14` | × 27 | ✓ 6 | plan participants cannot purchase more than &#36; 25000 of stock in any calendar year . |
| `text_15` | ✓ 3 | ✓ 2 | the price an employee pays per share is 85% ( 85 % ) of the lower of the fair market value of the company 2019s stock on the close of the first trading day or last trading day of the purchase period . |
| `text_16` | × 28 | ✓ 13 | the plan has two purchase periods , the first one from october 1 through march 31 and the second one from april 1 through september 30 . |
| `text_17` ★ | × 17 | ✓ 1 | for the years ended december 31 , 2012 , 2011 and 2010 , employees purchased 1.4 million , 2.2 million and 2.7 million shares , respectively , at purchase prices of &#36; 34.52 and &#36; 42.96 , &#36; 30.56 and &#36; 35.61 , and &#36; 41.79 and &#36; 42.00 , respectively . |
| `text_18` | ✓ 9 | ✓ 7 | the company calculates the value of each employee stock option , estimated on the date of grant , using the black-scholes option pricing model . |
| `text_19` | ✓ 1 | ✓ 3 | the weighted-average estimated fair value of employee stock options granted during 2012 , 2011 and 2010 was &#36; 9.60 , &#36; 13.25 and &#36; 21.43 , respectively , using the following weighted-average assumptions: . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 | Original column 4 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | ✓ 4 | × 27 | [empty] | 2012 | 2011 | 2010 |
| 1 | `table_1` | ✓ 14 | ✓ 8 | Expected volatility | 24.0% | 28.8% | 41.7% |
| 2 | `table_2` | ✓ 12 | × 17 | Risk-free interest rate | 0.8% | 2.1% | 2.1% |
| 3 | `table_3` | ✓ 10 | ✓ 9 | Dividend yield | 2.2% | 0.0% | 0.0% |
| 4 | `table_4` | ✓ 11 | × 19 | Expected life (years) | 6.1 | 6.0 | 6.1 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_20` | × 29 | × 28 | the company uses the implied volatility for traded options on the company 2019s stock as the expected volatility assumption required in the black-scholes model . |
| `text_21` | ✓ 8 | × 31 | the selection of the implied volatility approach was based upon the availability of actively traded options on the company 2019s stock and the company 2019s assessment that implied volatility is more representative of future stock price trends than historical volatility . |
| `text_22` | ✓ 5 | × 23 | the risk-free interest rate assumption is based upon the average daily closing rates during the year for u.s . |
| `text_23` | × 30 | × 33 | treasury notes that have a life which approximates the expected life of the option . |
| `text_24` | × 31 | × 22 | the dividend yield assumption is based on the company 2019s future expectation of dividend payouts . |
| `text_25` | ✓ 2 | ✓ 16 | the expected life of employee stock options represents the average of the contractual term of the options and the weighted-average vesting period for all option tranches . |
| `text_26` | × 32 | ✓ 15 | the company has applied forfeiture rates , estimated based on historical data , of 13%-50% ( 13%-50 % ) to the option fair values calculated by the black-scholes option pricing model . |
| `text_27` | × 33 | × 26 | these estimated forfeiture rates are applied to grants based on their remaining vesting term and may be revised in subsequent periods if actual forfeitures differ from these estimates. . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | ✓ 4 | × 27 | the of 2012 is 2012 ; the of 2011 is 2011 ; the of 2010 is 2010 ; |
| `table_1` | ✓ 14 | ✓ 8 | the expected volatility of 2012 is 24.0% ( 24.0 % ) ; the expected volatility of 2011 is 28.8% ( 28.8 % ) ; the expected volatility of 2010 is 41.7% ( 41.7 % ) ; |
| `table_2` | ✓ 12 | × 17 | the risk-free interest rate of 2012 is 0.8% ( 0.8 % ) ; the risk-free interest rate of 2011 is 2.1% ( 2.1 % ) ; the risk-free interest rate of 2010 is 2.1% ( 2.1 % ) ; |
| `table_3` | ✓ 10 | ✓ 9 | the dividend yield of 2012 is 2.2% ( 2.2 % ) ; the dividend yield of 2011 is 0.0% ( 0.0 % ) ; the dividend yield of 2010 is 0.0% ( 0.0 % ) ; |
| `table_4` | ✓ 11 | × 19 | the expected life ( years ) of 2012 is 6.1 ; the expected life ( years ) of 2011 is 6.0 ; the expected life ( years ) of 2010 is 6.1 ; |

</details>

[Back to contents](#contents)

<a id="case-19"></a>

## 19 · D · CDNS/2018/page_66.pdf-3

> what is the net effect of the adoption of new accounting standards?

This case belongs to the remaining group in which both methods missed evidence. Annual report `CDNS/2018`, page `page_66.pdf`. Each method kept **13/26** items. FinQA marked **2** items.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `table_1` | × 21 | × 25 | Source row 1 · Balance, December 30, 2017, as previously reported · &#36;341,003 |
| `table_6` | × 25 | × 20 | Source row 6 · Balance, December 30, 2017, as adjusted · 426,932 |

**First row of the original table** [empty] · Retained Earnings (In thousands)

**Last text item before the table** `text_8` cumulative effect adjustments to retained earnings the following table presents the cumulative effect adjustments , net of income tax effects , to beginning retained earnings for new accounting standards adopted by cadence on the first day of fiscal 2018 : retained earnings ( in thousands ) .

**Manual audit notes**

- **Required figures or conditions** Cadence adopted new standards on the first day of fiscal 2018. The cumulative after-tax adjustment to the opening retained earnings balance dated 2017-12-30 was 426,932 − 341,003 = +85,929 in thousands of dollars (adjusted `table_6` minus previously reported `table_1`). The three adjustments in the full table give the same result, 91,640 + 2,638 − 8,349.
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Only part of the effect is known. The net amount cannot be calculated.** The adjusted and previously reported balances ranked 25 and 21, outside the top 13. All three adjustment amounts were also missing from the retained rows. `text_1` (rank 6) says one adjustment reduced retained earnings by about USD 8.3 million. `table_7` (rank 4) gives the year's net income of 345,777 in thousands of dollars.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Only part of the effect is known. The net amount cannot be calculated.** The previously reported and adjusted balances ranked 25 and 20, respectively. Among the top 13, `text_8` (rank 3) explains the basis for the adjustments and `text_1` (rank 8) gives only one approximate decrease. `text_9` (rank 2) reports an income tax effect of USD 17.5 million already reflected in the revenue standard adjustment.
- **Explanation** Both methods placed the heading `table_2` at rank 1. It contains no amounts. Both methods missed the balances before and after adjustment and the three individual adjustment amounts.

<details>
<summary>Full page and items retained by each method (26 candidates)</summary>

**TF-IDF top 13 items** `table_2`, `text_8`, `text_9`, `table_7`, `text_10`, `text_1`, `text_7`, `text_4`, `text_2`, `text_5`, `text_11`, `text_12`, `text_14`

**MiniLM top 13 items** `table_2`, `text_9`, `text_8`, `text_10`, `text_13`, `text_2`, `text_5`, `text_1`, `text_15`, `text_11`, `text_4`, `text_7`, `text_0`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | × 16 | ✓ 13 | entity transfers of inventory , the income tax effects will continue to be deferred until the inventory has been sold to a third party . |
| `text_1` | ✓ 6 | ✓ 8 | cadence adopted the new standard on the first day of fiscal 2018 using the modified retrospective transition approach and recorded a cumulative-effect adjustment to decrease retained earnings in the amount of &#36; 8.3 million . |
| `text_2` | ✓ 9 | ✓ 6 | the cumulative-effect adjustment includes the write-off of income tax consequences deferred from prior intra-entity transfers involving assets other than inventory and new deferred tax assets for amounts not recognized under u.s . |
| `text_3` | × 17 | × 22 | gaap . |
| `text_4` | ✓ 8 | ✓ 11 | we anticipate the potential for increased volatility in future effective tax rates from the adoption of this guidance . |
| `text_5` | ✓ 10 | ✓ 7 | stock-based compensation in may 2017 , the fasb issued asu 2017-09 , 201ccompensation 2014stock compensation ( topic 718 ) : scope of modification accounting , 201d that provides guidance about which changes to the terms or conditions of a share-based payment award require an entity to apply modification accounting . |
| `text_6` | × 18 | × 18 | cadence adopted the standard on the first day of fiscal 2018 . |
| `text_7` | ✓ 7 | ✓ 12 | the adoption of this standard did not impact cadence 2019s consolidated financial statements or the related disclosures . |
| `text_8` | ✓ 2 | ✓ 3 | cumulative effect adjustments to retained earnings the following table presents the cumulative effect adjustments , net of income tax effects , to beginning retained earnings for new accounting standards adopted by cadence on the first day of fiscal 2018 : retained earnings ( in thousands ) . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 |
| --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 20 | × 24 | [empty] | Retained Earnings (In thousands) |
| 1 | `table_1` ★ | × 21 | × 25 | Balance, December 30, 2017, as previously reported | &#36;341,003 |
| 2 | `table_2` | ✓ 1 | ✓ 1 | Cumulative effect adjustment from the adoption of new accounting standards: | [empty] |
| 3 | `table_3` | × 22 | × 19 | Revenue from Contracts with Customers (Topic 606)&#42; | 91,640 |
| 4 | `table_4` | × 23 | × 14 | Financial Instruments—Overall (Subtopic 825-10): Recognition and Measurement of Financial Assets and Financial Liabilities | 2,638 |
| 5 | `table_5` | × 24 | × 21 | Income taxes (Topic 740): Intra-entity Transfers of Assets Other Than Inventory | (8,349) |
| 6 | `table_6` ★ | × 25 | × 20 | Balance, December 30, 2017, as adjusted | 426,932 |
| 7 | `table_7` | ✓ 4 | × 23 | Net Income | 345,777 |
| 8 | `table_8` | × 26 | × 26 | Balance, December 29, 2018 | &#36;772,709 |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_9` | ✓ 3 | ✓ 2 | &#42; the cumulative effect adjustment from the adoption of revenue from contracts with customers ( topic 606 ) is presented net of the related income tax effect of &#36; 17.5 million . |
| `text_10` | ✓ 5 | ✓ 4 | new accounting standards not yet adopted leases in february 2016 , the fasb issued asu 2016-02 , 201cleases ( topic 842 ) , 201d requiring , among other things , the recognition of lease liabilities and corresponding right-of-use assets on the balance sheet by lessees for all leases with a term longer than 12 months . |
| `text_11` | ✓ 11 | ✓ 10 | the new standard is effective for cadence in the first quarter of fiscal 2019 . |
| `text_12` | ✓ 12 | × 15 | a modified retrospective approach is required , applying the new standard to leases existing as of the date of initial application . |
| `text_13` | × 19 | ✓ 5 | an entity may choose to apply the standard as of either its effective date or the beginning of the earliest comparative period presented in the financial statements . |
| `text_14` | ✓ 13 | × 17 | cadence adopted the new standard on december 30 , 2018 , the first day of fiscal 2019 , and used the effective date as the date of initial application . |
| `text_15` | × 14 | ✓ 9 | consequently , financial information will not be updated and the disclosures required under the new standard will not be provided for dates and periods prior to the first quarter of fiscal 2019 . |
| `text_16` | × 15 | × 16 | cadence elected certain practical expedients permitted under the transition guidance within the new standard , which among other things , allowed cadence to carry forward its prior conclusions about lease identification and classification. . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 20 | × 24 | the of retained earnings ( in thousands ) is retained earnings ( in thousands ) ; |
| `table_1` ★ | × 21 | × 25 | the balance december 30 2017 as previously reported of retained earnings ( in thousands ) is &#36; 341003 ; |
| `table_2` | ✓ 1 | ✓ 1 | the cumulative effect adjustment from the adoption of new accounting standards: of retained earnings ( in thousands ) is ; |
| `table_3` | × 22 | × 19 | the revenue from contracts with customers ( topic 606 ) &#42; of retained earnings ( in thousands ) is 91640 ; |
| `table_4` | × 23 | × 14 | the financial instruments 2014overall ( subtopic 825-10 ) : recognition and measurement of financial assets and financial liabilities of retained earnings ( in thousands ) is 2638 ; |
| `table_5` | × 24 | × 21 | the income taxes ( topic 740 ) : intra-entity transfers of assets other than inventory of retained earnings ( in thousands ) is -8349 ( 8349 ) ; |
| `table_6` ★ | × 25 | × 20 | the balance december 30 2017 as adjusted of retained earnings ( in thousands ) is 426932 ; |
| `table_7` | ✓ 4 | × 23 | the net income of retained earnings ( in thousands ) is 345777 ; |
| `table_8` | × 26 | × 26 | the balance december 29 2018 of retained earnings ( in thousands ) is &#36; 772709 ; |

</details>

[Back to contents](#contents)

<a id="case-20"></a>

## 20 · D · GS/2017/page_86.pdf-1

> for the capital framework , what percent of the minimum supplementary leverage ratio consisted of a buffer?

This case belongs to the remaining group in which both methods missed evidence. Annual report `GS/2017`, page `page_86.pdf`. Each method kept **17/35** items. FinQA marked **1** item.

**Marked evidence and ranks**

| Marked item ID | TF-IDF | MiniLM | Source excerpt (original column order) |
| --- | --- | --- | --- |
| `text_5` | × 21 | × 33 | this deduction was not subject to a transition period . |

**First row of the original table** [empty] · For the Three Months Ended or as of December

**Second row of the original table** &lt;i&gt;&#36; in millions&lt;/i&gt; · 2017 · 2016

For ranking, the first two source rows (0 and 1) are combined into `table_0`. From `table_1` onward, the source row number is the candidate number plus one.

**Last text item before the table** `text_20` for the three months ended or as of december &#36; in millions 2017 2016 .

**Manual audit notes**

- **Required figures or conditions** The capital framework in the 2017 annual report requires a minimum supplementary leverage ratio of 5.0%, comprising a base requirement of 3.0 percentage points and a buffer of 2.0 percentage points. The buffer accounts for 2 ÷ 5 × 100% = 40% of the total requirement (`text_17`).
- **TF-IDF** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient with alternative evidence.** Among the top 17, `text_17` ranked 1 and gives 5.0%, 3.0%, and 2.0% directly. The only marked item (`text_5`) ranked 21 and says only that a deduction had no transition period.
- **MiniLM** **Automatic score** The excerpt missed at least one item marked as evidence by FinQA. Other items cannot count in its place. **Manual audit** **Sufficient with alternative evidence.** `text_17` also ranked 1. `text_5` ranked 33. The denominator is the required 5.0%. In `table_7`, 5.8% and 6.4% are the company's reported actual ratios.
- **Explanation** Both methods ranked the sentence that directly answers the question first. FinQA marked a different sentence as the sole evidence, so the automatic score records both as misses.

<details>
<summary>Full page and items retained by each method (35 candidates)</summary>

**TF-IDF top 17 items** `text_17`, `text_13`, `table_7`, `text_14`, `text_19`, `text_25`, `text_16`, `text_15`, `table_6`, `text_24`, `table_1`, `table_3`, `text_22`, `text_10`, `text_12`, `text_2`, `text_0`

**MiniLM top 17 items** `text_17`, `text_13`, `text_19`, `text_16`, `table_7`, `text_15`, `table_6`, `text_25`, `text_12`, `text_21`, `text_11`, `text_14`, `text_24`, `text_10`, `text_8`, `table_4`, `text_2`

★ marks an item identified as evidence for this question.

**Text before the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_0` | ✓ 17 | × 25 | the goldman sachs group , inc . |
| `text_1` | × 18 | × 21 | and subsidiaries management 2019s discussion and analysis in the table above : 2030 deduction for goodwill and identifiable intangible assets , net of deferred tax liabilities , included goodwill of &#36; 3.67 billion as of both december 2017 and december 2016 , and identifiable intangible assets of &#36; 373 million and &#36; 429 million as of december 2017 and december 2016 , respectively , net of associated deferred tax liabilities of &#36; 704 million and &#36; 1.08 billion as of december 2017 and december 2016 , respectively . |
| `text_2` | ✓ 16 | ✓ 17 | 2030 deduction for investments in nonconsolidated financial institutions represents the amount by which our investments in the capital of nonconsolidated financial institutions exceed certain prescribed thresholds . |
| `text_3` | × 19 | × 29 | the decrease from december 2016 to december 2017 primarily reflects reductions in our fund investments . |
| `text_4` | × 20 | × 27 | 2030 deduction for investments in covered funds represents our aggregate investments in applicable covered funds , excluding investments that are subject to an extended conformance period . |
| `text_5` ★ | × 21 | × 33 | this deduction was not subject to a transition period . |
| `text_6` | × 22 | × 24 | see 201cbusiness 2014 regulation 201d in part i , item 1 of this form 10-k for further information about the volcker rule . |
| `text_7` | × 23 | × 20 | 2030 other adjustments within cet1 primarily include the overfunded portion of our defined benefit pension plan obligation net of associated deferred tax liabilities , disallowed deferred tax assets , credit valuation adjustments on derivative liabilities , debt valuation adjustments and other required credit risk-based deductions . |
| `text_8` | × 24 | ✓ 15 | 2030 qualifying subordinated debt is subordinated debt issued by group inc . |
| `text_9` | × 25 | × 34 | with an original maturity of five years or greater . |
| `text_10` | ✓ 14 | ✓ 14 | the outstanding amount of subordinated debt qualifying for tier 2 capital is reduced upon reaching a remaining maturity of five years . |
| `text_11` | × 26 | ✓ 11 | see note 16 to the consolidated financial statements for further information about our subordinated debt . |
| `text_12` | ✓ 15 | ✓ 9 | see note 20 to the consolidated financial statements for information about our transitional capital ratios , which represent the ratios that are applicable to us as of both december 2017 and december 2016 . |
| `text_13` | ✓ 2 | ✓ 2 | supplementary leverage ratio the capital framework includes a supplementary leverage ratio requirement for advanced approach banking organizations . |
| `text_14` | ✓ 4 | ✓ 12 | under amendments to the capital framework , the u.s . |
| `text_15` | ✓ 8 | ✓ 6 | federal bank regulatory agencies approved a final rule that implements the supplementary leverage ratio aligned with the definition of leverage established by the basel committee . |
| `text_16` | ✓ 7 | ✓ 4 | the supplementary leverage ratio compares tier 1 capital to a measure of leverage exposure , which consists of daily average total assets for the quarter and certain off-balance-sheet exposures , less certain balance sheet deductions . |
| `text_17` | ✓ 1 | ✓ 1 | the capital framework requires a minimum supplementary leverage ratio of 5.0% ( 5.0 % ) ( consisting of the minimum requirement of 3.0% ( 3.0 % ) and a 2.0% ( 2.0 % ) buffer ) for u.s . |
| `text_18` | × 27 | × 35 | bhcs deemed to be g-sibs , effective on january 1 , 2018 . |
| `text_19` | ✓ 5 | ✓ 3 | the table below presents our supplementary leverage ratio , calculated on a fully phased-in basis . |
| `text_20` | × 28 | × 31 | for the three months ended or as of december &#36; in millions 2017 2016 . |

**Original table**

| Source row | Ranked candidate ID | TF-IDF | MiniLM | Original column 1 | Original column 2 | Original column 3 |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | `table_0` | × 32 | × 32 | [empty] | For the Three Months Ended or as of December |  |
| 1 | `table_0` | × 32 | × 32 | &lt;i&gt;&#36; in millions&lt;/i&gt; | 2017 | 2016 |
| 2 | `table_1` | ✓ 11 | × 26 | Tier 1 capital | &#36; 78,227 | &#36; 81,808 |
| 3 | `table_2` | × 33 | × 22 | Average total assets | &#36; 937,424 | &#36; 883,515 |
| 4 | `table_3` | ✓ 12 | × 28 | Deductions from Tier 1 capital | (4,572) | (4,897) |
| 5 | `table_4` | × 34 | ✓ 16 | Average adjusted total assets | 932,852 | 878,618 |
| 6 | `table_5` | × 35 | × 18 | Off-balance-sheetexposures | 408,164 | 391,555 |
| 7 | `table_6` | ✓ 9 | ✓ 7 | Total supplementary leverage exposure | &#36;1,341,016 | &#36;1,270,173 |
| 8 | `table_7` | ✓ 3 | ✓ 5 | Supplementary leverage ratio | 5.8% | 6.4% |

**Text after the table**

| Candidate ID | TF-IDF | MiniLM | FinQA page text |
| --- | --- | --- | --- |
| `text_21` | × 29 | ✓ 10 | in the table above , the off-balance-sheet exposures consists of derivatives , securities financing transactions , commitments and guarantees . |
| `text_22` | ✓ 13 | × 19 | subsidiary capital requirements many of our subsidiaries , including gs bank usa and our broker-dealer subsidiaries , are subject to separate regulation and capital requirements of the jurisdictions in which they operate . |
| `text_23` | × 30 | × 30 | gs bank usa . |
| `text_24` | ✓ 10 | ✓ 13 | gs bank usa is subject to regulatory capital requirements that are calculated in substantially the same manner as those applicable to bhcs and calculates its capital ratios in accordance with the risk-based capital and leverage requirements applicable to state member banks , which are based on the capital framework . |
| `text_25` | ✓ 6 | ✓ 8 | see note 20 to the consolidated financial statements for further information about the capital framework as it relates to gs bank usa , including gs bank usa 2019s capital ratios and required minimum ratios . |
| `text_26` | × 31 | × 23 | goldman sachs 2017 form 10-k 73 . |

</details>

<details>
<summary>Full text used to rank each table row, including its column labels</summary>

| Candidate ID | TF-IDF | MiniLM | Text generated from the FinQA table used for ranking |
| --- | --- | --- | --- |
| `table_0` | × 32 | × 32 | &#36; in millions the &#36; in millions of for the three months ended or as of december 2017 is for the three months ended or as of december 2017 ; the &#36; in millions of for the three months ended or as of december 2016 is for the three months ended or as of december 2016 ; |
| `table_1` | ✓ 11 | × 26 | &#36; in millions the tier 1 capital of for the three months ended or as of december 2017 is &#36; 78227 ; the tier 1 capital of for the three months ended or as of december 2016 is &#36; 81808 ; |
| `table_2` | × 33 | × 22 | &#36; in millions the average total assets of for the three months ended or as of december 2017 is &#36; 937424 ; the average total assets of for the three months ended or as of december 2016 is &#36; 883515 ; |
| `table_3` | ✓ 12 | × 28 | &#36; in millions the deductions from tier 1 capital of for the three months ended or as of december 2017 is -4572 ( 4572 ) ; the deductions from tier 1 capital of for the three months ended or as of december 2016 is -4897 ( 4897 ) ; |
| `table_4` | × 34 | ✓ 16 | &#36; in millions the average adjusted total assets of for the three months ended or as of december 2017 is 932852 ; the average adjusted total assets of for the three months ended or as of december 2016 is 878618 ; |
| `table_5` | × 35 | × 18 | &#36; in millions the off-balance-sheetexposures of for the three months ended or as of december 2017 is 408164 ; the off-balance-sheetexposures of for the three months ended or as of december 2016 is 391555 ; |
| `table_6` | ✓ 9 | ✓ 7 | &#36; in millions the total supplementary leverage exposure of for the three months ended or as of december 2017 is &#36; 1341016 ; the total supplementary leverage exposure of for the three months ended or as of december 2016 is &#36; 1270173 ; |
| `table_7` | ✓ 3 | ✓ 5 | &#36; in millions the supplementary leverage ratio of for the three months ended or as of december 2017 is 5.8% ( 5.8 % ) ; the supplementary leverage ratio of for the three months ended or as of december 2016 is 6.4% ( 6.4 % ) ; |

</details>

[Back to contents](#contents)
