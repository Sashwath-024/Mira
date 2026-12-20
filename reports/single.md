# How well can MIRA identify one reply?

20 December 2026 · local research · ₹0 incremental service spend

**Recommendation** Keep the [one-reply preview](../docs/single.md) experimental. The best simple model beats chance on unseen tasks but misses almost half the answers. The neural combination failed its prespecified test. No tested method reliably detects an unfamiliar model.

[Protocol](../research/single-v1.md) · [Data receipt](single-data.json) · [All comparisons as CSV](single-tables.csv) · [Scores and confusion matrices](single-results.json) · [External checks](single-transfer.json)

## What was learned from the answer alone

Four equally represented publisher labels give a 25% chance baseline. The table shows first-choice accuracy. Each row sees the same examples. The last column gives equal weight to each of three unfamiliar domains. The middle column gives each answer equal weight.

| Method | Familiar tasks, new items, 3,300 | New tasks, 6,000 | New tasks, equal weight |
|---|---:|---:|---:|
| Length | 31.7% | 25.5% | 33.4% |
| Formatting and shape | 58.7% | 37.4% | 32.7% |
| Character sequences | 67.4% | 53.2% | 55.5% |
| Byte CNN, three seeds | 66.0% | 42.4% | 47.7% |
| Frozen BGE with linear classifier | 52.2% | 33.0% | 38.4% |
| Equal average of the preceding three | 68.1% | 49.5% | 55.4% |
| Average including formatting | 67.7% | 48.8% | 50.4% |
| Character model trained on shuffled labels | 25.5% | 24.4% | 22.5% |

**Primary result.** The average minus the character model was −0.09 percentage points, with a 95% paired bootstrap interval of −1.50 to +1.42 points. We resampled complete items within each new domain 10,000 times. This describes those three domains and fitted models only. Gains of 3.72 points on narrative QA and 3.33 on math did not offset a loss of 7.33 on XSum. Math had only 30 items, versus 470 and 1,000. The planned gain of over five points, 70% accuracy and ≤10% unfamiliar acceptance were missed.

**Why one answer can fail.** All four labels gave the same normalized text on 413 of 1,000 BoolQ items. The ensemble reached 38.7% on held-out BoolQ and 99.5% on held-out GSM8K. A model can exploit a benchmark's answer conventions without learning a signature that travels. By length (≤20, 21–199, ≥200 characters) it scored 51.8%, 74.3%, 83.9% on familiar tasks and 40.0%, 40.5%, 55.9% on new tasks. Length and task are confounded. Asking for more words alone has no demonstrated causal benefit.

## How often the system guesses when it should abstain

| Ensemble | Family before rejection | Known accepted | Right among accepted | Unfamiliar accepted |
|---|---:|---:|---:|---:|
| Familiar tasks | 80.5% | 2,944/3,300 | 2,146/2,944 | 1,446/1,650 |
| New tasks | 67.9% | 5,506/6,000 | 2,791/5,506 | 2,735/3,000 |
| Preview filters, familiar tasks | — | 1,807/3,300 | 1,482/1,807 | 846/1,650 |
| Preview filters, new tasks | — | 4,484/6,000 | 2,383/4,484 | 2,203/3,000 |

The first two rows use the lower tenth percentile of known calibration confidence, retaining ties. The last two also suppress replies with ≤20 stripped characters after masking. This display choice was made after analysis. Its numbers are retrospective. It hides many answers including correct ones. Only 2,383 of all 6,000 new-task replies got a displayed correct first choice.

**Different publisher.** We tested all 93 paired items in [Julien Mer's MIT determinism benchmark](https://github.com/julienmerconsulting/llm-determinism-bench) across five other reported versions, GPT-5.4 nano, GPT-5.4, Haiku 4.5, Opus 4.7 and Opus 4.8. [Receipt and license](single-external-source.json). Seven normalized answer strings overlapped training. Family was correct on 240/465 (51.6%), below always guessing Claude (60%). The threshold accepted 456/465. The additional preview length filter displayed 285/465. None of the five versions were fit labels. Among previously exposed Gemini groups from [cyrusae](https://huggingface.co/datasets/cyrusae/grounding-gap-exp1) and [heihei](https://huggingface.co/datasets/heihei/llm-psychology-raw-data), 10,986 of 10,998 eligible answers passed the original threshold. See [Pilot 11](pilot11.md) for CC BY 4.0 provenance and route limitations. No Gemini class was trained.

**Separate rejection experiment.** In the [locked follow-up](../research/single-rejection.md), six more domains supplied 250 paired items each. LSAT and Dyck lacked full source coverage. Combining character confidence with similarity to the predicted training centroid reduced unfamiliar acceptance from 96.0% to 68.4%. Known coverage fell from 96.7% to 67.0%, accuracy among accepted knowns rose from 37.4% to 41.7%, and correct accepts per known answer fell from 36.2% to 27.9%. Acceptance on the exposed five-version sample fell from 90.3% to 50.8%. This fails the coverage requirement. [Full results](single-rejection.json).

## Data and controls

Credit Desai et al., [What AI Benchmarks Actually Measure](https://huggingface.co/datasets/madesai/what-ai-benchmarks-actually-measure), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Pinned revision and file digests](../mira/single/acquire.py). We projected final text, hashed item and subset keys, grouped by domain, masked provider and model markers and kept derived data private. Nine complete domains contributed 7,000 matched items across six labels (42,000 available answers). Wiki Fact lacked the full set. Item keys cannot establish identical system prompts or rule out paraphrases across IDs. The source lacks independent serving receipts. These results cannot establish actual backend, effort or app version.

Only GPT-4o mini (July 2024), GPT-5 nano (August 2025), Claude 3.5 Haiku (October 2024) and Claude Sonnet 4.5 (September 2025) supplied fit labels. Grok 4.1 Fast and Qwen3 30B stayed outside training and calibration. Grouped splits retained 14,300 fit, 2,200 development, 2,200 calibration, 4,950 familiar test and 9,000 new-domain records including the two stress groups at evaluation only. No prompts, metadata, screenshots or personal chats entered the classifiers.

Character logistic regression used full-text hashed 1–5 character TF-IDF. Three scratch byte CNNs used five epochs each and up to 512 bytes split between beginning and end. BGE-small-en-v1.5 used the first 512 tokens. No fine-tuning of the encoder. Identical and near-training answers were flagged using normalized text and four-character cosine ≥0.90 in the training vocabulary, which may overflag short answers. Excluding flags left 2,205 familiar known answers at 76.9% and 5,979 new known answers at 49.6%. Excluding broad model-name and year markers separately yielded 49.1% on 5,757 new known answers.

The first passive archive write failed on a duplicate length field. We retained that run, renamed the metadata field and reran the fixed protocol. Reloaded scores reproduced exactly in the evaluation batch. A separate desktop-path check on 12 answers reproduced first choices despite floating-point rounding. An independent AI reviewer replayed the stored decisions and checked the rejection tradeoff. AI assistance covered implementation, data checks, analysis and writing. No sealed data, paid calls, hosted live tests or autonomous optimization were used.

## Can one carefully designed question help?

This is a separate local experiment. Each of 12 local models supplied two references before we generated one independent query with the same prompt. We also queried Sailor and Phi outside the gallery. Each draw used temperature 0.7 and a 768-token limit. The Pilot 8 verifier and character cosine both compared the query to the references. There was no rejection threshold. Both methods assigned both outside sources a known label in each experiment.

| Prompt | Valid slots | Known models with all three draws | Verifier | Cosine | Valid character range |
|---|---:|---:|---:|---:|---:|
| [Ten parts](../mira/single/probe.txt) | 33/38 | 9/12 | 7/12 | 7/12 | 315–1,627 |
| [Six parts](../mira/single/compact.txt) | 34/38 | 10/12 | 9/12 | 9/12 | 269–1,534 |

[First run](single-probe.json) includes three capped OSS20B generations and capped Qwen500 and LFM350 queries. One extra [transport timeout](../research/single-timeout.md) was retried without changing the seed or generation budget. The [shorter run](single-compact.json) retained three OSS20B caps and a capped Coder500 reference. It missed the [planned](../research/single-compact.md) 11/12 complete-source requirement. A valid stop does not guarantee all instructions were followed.

Only one question per design and one query per source were tested. Different prompts and draws preclude a claim that shorter is better. The desktop preview uses the passive model and has no reference bank from the user's apps.

## Next decision

Seek a separately licensed paired collection with many common natural prompts, known release identifiers and independently documented serving routes across GPT, Claude and Gemini. Hold out entire publishers, task templates and close sibling releases. Compare the character model first with any proposed neural alternative at matched known coverage. Report correct accepted answers per attempt and false matches together. Personal one-off examples may check the interface. They cannot fill the missing independent training or testing groups.
