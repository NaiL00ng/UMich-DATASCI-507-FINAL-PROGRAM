# Local LLM summaries of FinQA development excerpts

This exploratory pilot asks whether a local instruction model can summarize the financial evidence selected for a question, calculate an answer when the inputs suffice, and identify a missing input when they do not. It uses the frozen development rankings and the corresponding FinQA page text. The sampling rule uses excerpt length and question ID.

## Inputs and generation

For each of the 883 development questions, both rankings retain the first `floor(page items / 2)` items. Questions are sorted by the combined length of their TF-IDF and MiniLM excerpts, measured in the original project's tokens, and divided into four groups. Within each group the five lowest hashes of `508|question_id` select the questions. The resulting 20 questions come from 20 distinct annual reports. Each method contributes one excerpt per question, with method order alternating between pairs.

Each new chat receives the question and the selected items in rank order, with item IDs for citations. The prompt asks for a two- or three-sentence summary with an answer or an explanation of missing information. The model only sees one excerpt at a time. The same prompt and settings apply to both methods. [Full prompt, sampling rule, input checksums and generation settings](dev_qwen35_9b/protocol.json) · [Exact excerpts](dev_qwen35_9b/inputs.jsonl)

Ollama served `qwen3.5:9b` on localhost using MLX and NVFP4 weights in Safetensors format. Temperature was 0, seed 508, extended thinking disabled, context 4,096 tokens and maximum generated length 160 tokens. The runner records the model digest, visible text, finish reason, prompt and generated token counts, and elapsed wall time for each request. [Model record](dev_qwen35_9b/model.json) · [Responses and timings](dev_qwen35_9b/outputs.jsonl)

## Observed results

All 40 calls returned visible text. Ollama counted 470–1,577 prompt tokens. The sum of sequential request times was 194.7 seconds, with a mean of 4.87 and median of 4.77 seconds per excerpt. 35 responses stopped normally and 5 reached the 160-token output limit. At the same mean speed, 2,294 calls for a single test budget would take about 3.1 hours for generation alone. No test requests were made.

Each judgment below compares the visible response with its own question and excerpt. The categories are exploratory, assigned by AI-assisted inspection after generation, and await the project author's review. Each excerpt receives one primary judgment. The source notes record secondary issues, including incomplete citations or ambiguous units. These counts describe 20 paired development questions.

| Primary judgment | TF-IDF excerpt | MiniLM excerpt | Total |
|---|---:|---:|---:|
| Complete answer supported by the excerpt | 1 | 3 | 4 |
| Correctly identified a missing input | 2 | 2 | 4 |
| Declined even though an answer could be calculated | 10 | 5 | 15 |
| Incorrect or unsupported result | 3 | 5 | 8 |
| Relevant facts supplied, requested answer incomplete | 1 | 1 | 2 |
| Question wording or source interpretation unresolved | 3 | 4 | 7 |

For the 2016–2017 debt maturities in case 1, both excerpts supplied 204,079 and 766,451 (thousands of dollars). Both responses declined to calculate the increase of about 275.6%. For the October 2008 share count in case 11, the MiniLM response cited 29,704 shares at an average price of $5.99 but multiplied them to obtain $17,792.46. The product is approximately $177,926.96. The two numerical errors classified for case 20 were much smaller, each reporting −65.8% where the cited operands give −65.9% at one decimal place.

[Case notes for questions 1–10](dev_qwen35_9b/assessment_01_10.json) · [Case notes for questions 11–20](dev_qwen35_9b/assessment_11_20.json)

## Replay

With the recorded model available in local Ollama and the project's Python environment active, run from the repository root. These commands write to a separate local directory. The second command resumes after the first pair.

```sh
python llm_pilot/run_dev.py --out reproduced/qwen35-dev-replay --limit 2
python llm_pilot/run_dev.py --out reproduced/qwen35-dev-replay
```

`--prepare-only` reconstructs the 40 inputs without calling Ollama. A replay checks the local model digest and frozen development input hashes. Wall time depends on hardware load, warm-up and the length of the actual responses.
