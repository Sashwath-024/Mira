# Study 988: new free replies, and whether several places help

24 December 2026. $0. [Plan](../research/study988.md) locked before scoring; numbers in `score988.json`.

## Sources found

One bounded search of GitHub, the web and open-data sites. Ranked by use to MIRA:

| Source | Licence | Target companies | Amount | Kind of text |
|---|---|---|---|---|
| 1. [Vegetarian and vegan nutrition chatbot study](https://www.frontiersin.org/articles/10.3389/fpubh.2026.1921819/full#supplementary-material), files S3 and S6 | Article CC BY; no separate licence stated for the files | GPT-5.4 Thinking, Gemini 3.5 Flash, DeepSeek V4 Pro, also Copilot and Doubao | 58 English answers each | **Real websites, not the API**, May 2026. Not opened or scored |
| 2. [LLM Econ Beliefs](https://github.com/PolicyEngine/llm-econ-beliefs) | MIT | All six: Kimi K3 and K2.6, Qwen3.8 Max and 3.7 Max, DeepSeek V4 Pro, five Claude, six GPT and five Gemini versions | About 420 short reasons per version, one with 555 | Economics, about 370 characters each, by API |
| 3. [DeseretBench](https://github.com/DeseretBenchDev/DeseretBench) | CC BY-NC-SA 4.0 | Kimi K3, Qwen3.8 Max, DeepSeek V4.1 Flash, Gemini 4 and 3.8, many Claude; no GPT | 80 to 120 per version | Open answers on one narrow topic |
| 4. [Propaganda](https://github.com/mii-llm/propaganda) | Apache 2.0 | GPT-6.2 Sol, GPT-6.3 Astra, Gemini 4 Argon and Carbon, Qwen4 Max and 35B, DeepSeek V4.1 Flash, Claude 5.5 | About 200 to 500 rows per version, many repeated | Short political reasons in **Italian** |
| 5. [Router Index](https://github.com/aw3-technology/router-index) | CC BY 4.0 | Claude 5.5 mostly; 18 DeepSeek and 11 GPT | 276 distinct answers | Everyday chat, English |
| 6. [MoralityBench](https://github.com/FreecaseAI/moralitybench-data) | CC BY 4.0, some questionnaires excluded | Several current versions | 147 written answers | Rest is ratings |

Set aside for having no licence on GitHub: `JennyHuang19/monitor-self-preference`, `JennyHuang19/investigator-bench`, `VectifyAI/pageindex-benchmarks`, `Desai0Aryan/who-wrote-it`, `kwartler/waiback.org`. Two [Zenodo](https://zenodo.org/records/25403079) records were looked at: one could not be read because the fetch service was at its limit, the other does not name its models. The search found no open English set of ordinary GPT-6 or Gemini 4 chat answers.

**Curly apostrophes**, share of replies having any apostrophe that use curly ones:

| | Claude | GPT | Gemini | DeepSeek | Kimi | Qwen |
|---|---|---|---|---|---|---|
| BullshitBench | 0% | 96% | 48% | 77% | 34% | 56% |
| DeseretBench | 0% | none there | 74% | 5% | 4% | 100% |
| Econ Beliefs | 0% | 58% | 0% | 19% of 16 | 21% | 0% |

By API, Claude never uses them in any of the three. For the others it changes from place to place, so it is a false clue. This backs the laptop thread's finding.

## Does learning from several places help?

**Not shown.** The locked condition was not met. Same amount of text each time, five companies, guessing gives 20%:

| Left-out place | One place | Other place | Half of each |
|---|---|---|---|
| BullshitBench | 33% (Deseret) | 27% (Econ) | 32% |
| DeseretBench | 24% (Bullshit) | 34% (Econ) | 26% |
| Econ Beliefs | 24% (Bullshit) | 22% (Deseret) | 22% |

The mix beat the average of the two single places only on BullshitBench, and never the better one. With GPT included, DeseretBench gave 24%, 20% and 25%.

This doesn't show that more places are useless. Only 124,000 characters per company could be matched, because DeepSeek has so little in the smaller sets, and every score is close to guessing.

**Not in the plan:** adding all of Econ Beliefs to all of BullshitBench's training text moved DeseretBench from 42.3% to 43.4%, a gain of 1 point (95% range -1 to 3). So one small, narrow extra set doesn't fix a new place. DeseretBench has now been scored many times and is no longer a clean test.

## What to do with this

- Keep source 1 closed and use it once, as a company-level final on real websites. It covers GPT, Gemini and DeepSeek in older versions, so it says nothing about exact versions.
- Sources 2 and 5 can join the laptop's training mix, but expect little by themselves.
- The gap in ordinary text looks larger than free sets can close. Asking for numbers remains the stronger path.
