# MIRA | New agent briefing

> This describes the project on 22 December 2026, up to study 961. For the current state read [START-HERE.md](START-HERE.md).

**Model Identification through Response Analysis** · Windows development snapshot after study 961 · 22 December 2026, local project dates. Read this file first. The user wants an honest, usable identifier for an anonymous AI from as little as one ordinary reply. The strongest controlled result does not establish reliable attribution of arbitrary chat. There is no defensible percentage of the end goal completed.

## Resume in one minute

1. If you have local access, open `<MIRA folder>` on branch `main`. The parent Documents folder contains unrelated material. Keep your scope to MIRA. If you have the portable snapshot, open the extracted repository root. Distinguish source-only review from the prepared machine.
2. Read [AGENTS.md](AGENTS.md), [STATUS](STATUS.md), [original protocol](research/protocol.md), [decisions](docs/decisions.md), [latest report](reports/training960.md), [real project tests](reports/transfer958.md) and [storage](docs/storage.md). README and older roadmaps describe historical states. Study numbers are experiment IDs, with gaps and amendments. There have not been 961 consecutive milestones.
3. Check Git and the interpreter before changing files. On the original PC the Python environment, datasets, checkpoints and numeric banks are deliberately local. A portable source archive cannot run trained inference by itself. Keep the prepared workspace, including ignored directories and Git history. No live collection or optimization was left running by this handoff.
4. Latest completed work is the **961 rejection experiment**. The classifier and veto were trained, scored and saved locally. No new default was released. If continuing the research, the next study number could be 962. This is a suggestion, not an existing protocol.
5. Do not silently restart, discard failures or announce a new best model on a favorable subset. Tell the user what improved in ordinary language and what remains broken. They prefer proactive work, low manual effort and no false optimism.

## User goals and standing constraints

- Primary product today is passive, single-reply exact-version attribution of anonymous text, including code, with a useful unknown or inconclusive result. Only the visible assistant answer is available. The prompt, account, API headers, response time, system instructions and model name cannot be assumed. Disallow learning self-identification and formatting leaks from collection tools. Family and reasoning effort are separate tasks.
- Interactive identification, diagnostic question choice, multi-reply evidence and self-correction are valuable secondary modes. They cannot be used to inflate a one-reply number. Earlier ambitions included broad version coverage, robust identification under wrappers, an auditable MIRA-DB, scientific contribution and a publishable paper. No novelty, universal identification, publication readiness or absolute accuracy guarantees have been established.
- Current scope is the following 20 **recorded labels**. Do not infer public product availability or user account access from the strings. Release aliases and provider routing matter.
  - OpenAI (8) — gpt-6-astra, gpt-6-luna, gpt-6-sol, gpt-6.1-sol, gpt-6.1-terra, gpt-6.2-astra, gpt-6.2-sol, gpt-6.3-astra.
  - Anthropic (8) — claude-fable-5, claude-fable-5-1, claude-fable-5-2, claude-haiku-5-5, claude-opus-5, claude-opus-5-5, claude-sonnet-5, claude-sonnet-5-5.
  - Google (4) — gemini-4-argon, gemini-4-carbon, gemini-4-hydrogen, gemini-4-neon.
  - Machine ordering comes from the sorted forms counts in [current-input.json](reports/current-input.json) via [rise.py](mira/unified/rise.py). Never substitute this prose order for the class array.
- **₹0 / $0 incremental expenditure.** No paid calls, new subscriptions, billable infrastructure, publishing, remote jobs or data uploads without the user's explicit approval. Recheck if relevant. Web subscriptions do not confer API rights. Prefer offline local computation and permission-checked public downloads.
- No automated Arena interaction, hidden routing inference, mislabelled proxy data or attempts to extract provider secrets. Arena began as a historical catalogue. The user broadened eligibility to independently identified models. Observe separate collection, retention, training, licensing, attribution and redistribution limits. MAABench and some labs have private or noncommercial limits. Preserve test-only restrictions on Column Tax and other evaluation sources. Never use leaked test outcomes for fitting.
- Do not share raw replies, individual feature banks, user files, private trained weights, secrets, provider credentials, hidden reasoning or proprietary materials. Do not execute remote code, pickle, models with custom loaders or unreviewed archives. Respect the local agent rules on bounds, pins, storage and independent review. No autonomous optimization loop until a trustworthy evaluation exists.
- The folder once reached 45.4 GB per the user. Past cleanup retired only verified redundant assets. Check size before and after work. Preserve experiments, negative results and unknown files. Follow [restoration rules](docs/storage.md). Never run git clean, wipe data/runs, or reinstall over the working environment to save space.

## How to interpret the evidence

**Forced accuracy** is top-1 exact version over known attempts before a rejection screen. **Coverage** is known attempts retained / known attempts. **Selective accuracy** is correct retained / known retained when measured on knowns. **End-to-end known success** is correct retained / all knowns. **False acceptance** is named replies / outside replies. Rejection rate is its complement. Accuracy on names returned in a mixed stream also depends on outsider prevalence. A family hit can still be a version error. Never pool unlike sources into a single consumer-chat score.

Some reports hold classifier identity fixed while swapping screens. In check957 and check958 use the joint field for retained 954 hits. In model960 use the identity variant's retained field. In veto961, original means frozen 954 rejection with 960 fused identities. Matched thresholds are retrospective descriptions at equal known count, never deployable operating points. Prompt, session, seed or file groups determine the uncertainty unit. Repeated answers are not independent studies.

## Latest state and actual numbers

[959–961 report](reports/training960.md), [model metrics](reports/model960.json), [per-version audit](reports/audit960.json), [rejection](reports/veto961.json). Primary comparison is the predeclared equal mixture of new specialist evidence added to 954. The strongest secondary variant is not automatically the winner.

| Evaluation | Before 954 | Combined 960 | Important qualification |
|---|---:|---:|---|
| SpeechMap, held questions | 711/4000 | 2216/4000 | 17.78% → 55.40%. Neural addition alone 2399/4000. Same publisher |
| GPT versions on SpeechMap | 290/1600 | 893/1600 | Includes all eight labels |
| Gemini versions on SpeechMap | 81/800 | 386/800 | Includes all four labels |
| Claude versions on SpeechMap | 340/1600 | 937/1600 | Includes all eight labels |
| Original GPT-6.1 Sol coding | 0/10 | 3/10 | Four tasks. Only one kept by 954 and 961, zero correct retained |
| Gemini Neon research | 0/3 | 0/3 | One file. Family hits fell from 3 to 0 |
| Claude AgentLogs | 10/33 | 15/33 | 27 sessions. With prior screen 9 → 10 correct retained |
| Other Claude research | 15/26 | 15/26 | Four files |
| External projects | 253/478 | 178/478 | Meaningful regression |
| Held team coding | 472/1386 | 459/1386 | Controlled interactions |
| Shared questions | 43/189 | 46/189 | Small and exposed |
| Matched all-version forms | 14/200 | 14/200 | 7% vs 5% uniform guess reference |

**Unknown rejection is the critical failure.** The frozen 954 screen accepted 796/800 unseen SpeechMap versions. The 960 centroid attempt accepted 800/800 and damaged prior gains. Study 961 accepted 789/800. It rejected only 11, including zero of 400 Claude 5.6 replies. Its improvement was too small. It kept 3,909/4,000 knowns with 2,188 correct retained. AgentLogs false accepts fell 137 → 136/1,440 but older versions appeared in negative training. Team false accepts fell 215 → 198/430 while sacrificing 27 correct answers. The original screen at equal known count achieved 193 false accepts. No release was justified.

### What was built

- [Features and baseline neural implementation](mira/unified/fingerprint944.py) use [intake944](mira/unified/intake944.py) hashed word 1–2 grams, character and shape 2–5 grams, 2,048 bins each, plus style statistics. Standardize and clip style using training statistics. The neural encoder has 96 language and 32 style units, 64 fused units and version and three-family heads. The standard setup uses seeds 944–946, 18 epochs, batch 128, AdamW, auxiliary family loss weight .3 and gradient clipping. These are attribution classifiers, not new generative LLMs.
- 949 extended 944 with ledger-checked training interactions. 954 masked labels unavailable in each training panel during the version loss only. All 20 compete at inference. Its logistic screen used Pi, team Kimi and 500 older explicit AgentLogs controls from 951. Never call those 500 an independent test again.
- 959 collected original [SpeechMap](https://github.com/xlr8harder/speechmap-data/tree/00d259c80d6c8795d951e13cf4dd712aa450364d) answers using bounded downloads and Git verification. These are controlled tasks, not 13,000 natural human conversations. Retained 21,800 total across 13,000 train, 4,000 calibration, 4,000 known test, 800 outsider test. Each target has 650/200/200. Four outside versions each have 200, DeepSeek V4 Flash and Pro and Claude Opus and Sonnet 5.6. Earlier versions or families can still be familiar.
- [Original parsing](mira/unified/speech959.py) plus [native pass](mira/unified/native959.py) handle visible stopped messages, masking, IDs, exact requested and returned version checks, dated Claude mappings and native spelling. See [amendment](research/native959.md) and [outside rules](research/outsiders959.md). API model checked when supplied. Native fallback accepts the base parser, so re-audit missing API fields before stronger claims. Dated audit counts precede filtering. The combined bank includes the original pass. Do not append them. Response-ID uniqueness checks concern eligible pools. Split normalized question hashes, remove prefix collisions, sample per version. No repeated version–question pair within each tested split. Each pair of versions shares 115–138 held prompts. No held prompt contains all 20. The 20-label forms check is separate.
- [960 training](mira/unified/model960.py) fits a balanced linear classifier and a single-seed neural specialist. [Scoring](mira/unified/score960.py) rescales centered specialist logits using calibration RMS and adds their mean to 954. The new support score uses similarity to known centroids alongside the old screen. [Audit](mira/unified/audit960.py) checks per-version results. [961 training negatives](mira/unified/control961.py) contribute 650 each from GPT-5.5, GPT-5.6 Sol, Gemini 3.6/3.7/3.8 Flash and Claude Sonnet 4.6. No Opus 4.8 example survived into training. [Veto](mira/unified/veto961.py) adds a binary logistic check trained only on eligible training prompts, with a conservative known calibration threshold. It can only remove previous matches.

## History in order

For every table, experiment, negative result, sample-size caveat, related-work link and reproduction instruction, follow [STATUS](STATUS.md), the individual reports, the research locks and their corresponding docs. The portable companion includes a complete commit chronology and file index.

1. **Phase 0 and smoke.** Original commit 3858a3a, 76 catalogue rows, 20 organizations, SQL, pilot budget and eight tests. [Feasibility](reports/phase-0.md). [Smoke](reports/smoke-v1.md) had 96 rows, only 2/12 complete blocks. Length beat the CNN. The 25-call cap diagnostic left three incomplete even at 256 tokens, giving 9/12 potential complete blocks. Keep the original failed audit.
2. **[Pilot 2](reports/pilot2.md)** used five deployments, 640 planned cells, 663 attempts, 629 usable replies and 29/32 globally complete tasks. Heavy 32-byte normalization could remove natural length signal. [Reassessment](reports/pilot3-reassessment.md) challenged completion selection and length confounding. Differential fingerprinting remains unproven.
3. **[Pilot 3](reports/pilot3.md)** covered 800 answers, 400 pairs, 50 episodes, five deployments, ten panels. Multi-answer evidence rose from 47.9% at two to 82% at sixteen. Neither differential features nor adaptive order cleared gates. Objective diagnostics, correctness, formatting, perturbations and collection size matter.
4. **[Pilot 4](reports/pilot4.md)** expanded to eight deployments, 128 development episodes, 5,440 scheduled answers. At 32 slots fusion got 109/128 and ensemble 111/128. Investigated formatting shortcuts and candidate-specific diagnostics.
5. **[Pilot 5](reports/pilot5.md)** tested system-instruction transfer, matched relatives, held families and [completion repair](reports/pilot5-remediation.md). Under a new instruction, neutral repeats got 157/192 at eight versus 150/192 with terse exposure. Qwen500 failed badly.
6. **[Pilot 6](reports/pilot6.md)** ten known deployments, 14,000 scheduled slots and 160 controls. Self-correction moved one recall from 24/40 to 29/40, inconclusive, hurting others. Danube quality and rejection concerns blocked promotion.
7. **[Pilot 7](reports/pilot7.md)** optimized selection and outsider rejection. 9,920 slots plus repair controls, six-question false accepts fell 164 to 88 of 168. Completion and generalization limits remained.
8. **[Pilot 8](reports/pilot8.md)** local preview with same-question verifier 311/320 known rankings, 290/320 under joint shift. **[Pilot 9](reports/pilot9.md)** optional recheck reduced false accepts from 28 to 4/64, driven by Phi. Smol360 coverage failed. **[Pilot 10](reports/pilot10.md)** four ranked questions beat shuffled on both days, but missed repeat protection for Coder1500. Keep the longer fallback.
9. **[Pilot 11](reports/pilot11.md)** replayed 44,000 public records. Four replies got 98% on words and 73.5% on questionnaires for reported settings. **[Pilot 12](reports/pilot12.md)** ran 4,896 local calls. Two-reply gain uncertain, four completion checks failed. No verified live hosted API collection. The user supplied three screenshots per app for one nostalgia prompt. The answers overlap heavily, lack exact backend version evidence and must not be relabelled as training truth.
10. **Passive pivot.** The user explicitly prioritized one ordinary answer over more milestones. [Single](reports/single.md) used 14,300 benchmark answers, 49.5% on four shifted historical groups. [MAABench and related work](reports/maa.md), [ATLAS-inspired](reports/atlas.md), [Diversity](reports/diverse.md) and [Conversation](reports/fresh.md) explored stylometry, neural ensembles, publisher transfer, open-set tests and controls. ATLAS-inspired 78.93% on one shifted setting failed broader promotion. Cross-publisher Mer rose 61 → 147/465. Shared-chat macro 84.6% dropped to 40.2% in tutoring. These historical tasks are easier or different from exact version attribution.
11. **Frontier and unified.** [Current](reports/current.md), [Unified](reports/unified.md), [Transfer](reports/transfer.md), [visible coding](reports/visible.md), [research sessions](reports/work935.md), [provider links](reports/work937.md), [weekly agents](reports/work940.md), [verification](reports/verification942.md) and [transfer 943](reports/transfer943.md). Comparability and label quality dominated. Apparent agent separation in one environment frequently collapsed with unrelated tasks or publishers. Earlier percentages quoted in chat used changing denominators. Do not treat them as a learning curve.
12. **944–948.** [Neural Lab](reports/neural944.md) used 3,064 distinct work and outsider reply prefixes from 54 repositories, 70/106 on one developer, 11/200 forms. Separate screening lost coverage. [Reproduction](docs/neural944.md).
13. **949–952.** [Team data](reports/team949.md) added ledger-checked controlled turns. Held coding rose 211 → 568/1,386 with smaller external gains. [AgentLogs](reports/projects950.md) distinguished session claims from actual message labels. The newer 949 screen accepted 144/500 older answers vs 45 before. Weak session-only GPT-6 answers stayed separate. Five Gemini examples lacked terminal stop evidence.
14. **953–955.** [Conditional and screen experiments](reports/conditional954.md) trained on 8,782 rows, shared-question hits rose 32 → 43/189 but coding fell 568 → 472 and forms stayed 14/200. Confidence gap worsened outsider acceptance. Earlier download timeouts in this document were resolved subsequently.
15. **956–958 and resumed 953.** [Fresh tests](reports/transfer958.md) added 74 enrolled replies across eight releases plus 1,440 older outside controls, all evaluation-only. AgentLogs contributed 33 Claude replies in 27 sessions. 954 got 10/33 vs 2/33 for 949, older false accepts 137 vs 460. Other contributions were 26 research replies, three linked Neon, two Claude controls and ten GPT Sol coding replies. Rewritten text served as a lead to originals only. 949 and 954 both missed every exact version on Sol and Neon.
16. **959–961.** See results above. 961 was locally complete when the user requested transfer. No pilot, production release or manuscript should be inferred beyond the recorded evidence.

## Running the original workspace

Use PowerShell from the repository root. Python 3.15.3 was installed in the local venv. The project metadata permits Python ≥3.11 but the historical stack has specific pins. Preserve the working interpreter. Check [tooling](docs/tooling.md), [CPU requirements](requirements-win-cpu.txt) and study-specific guides. Avoid globally installing packages or assuming pyproject alone supplies dependencies.

```powershell
Set-Location '<MIRA folder>'
git status --short
git log -5 --oneline
.\.venv\Scripts\python.exe -V
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m mira.plan
.\.venv\Scripts\python.exe -m mira.audit
.\.venv\Scripts\python.exe -m mira.reproduce
```

The latest full test run had 182 tests. Legacy completion failure and reproducible historical metrics can coexist. Neither validates new accuracy. For offline comparison with all dependencies and pinned local artifacts present, run the following. Some commands rebuild derived arrays, fit a small screen or verify equality. Do not overwrite a mismatching report.

```powershell
.\.venv\Scripts\python.exe -m mira.unified.check957
.\.venv\Scripts\python.exe -m mira.unified.score960
.\.venv\Scripts\python.exe -m mira.unified.audit960
.\.venv\Scripts\python.exe -m mira.unified.veto961
```

For full reconstruction, follow the individual study dependencies. Older data and assets must be prepared first. See [Neural 944](docs/neural944.md), [949](reports/team949.md), [950](reports/projects950.md), [954](reports/conditional954.md), [958](reports/transfer958.md) and [960](reports/training960.md). The new modules under mira.unified are speech959, native959, control961, model960, score960, audit960 and veto961. The metadata discovery script is optional for replay. It depends on a changing search index. Retain the local caches. Verify exact weights and inputs by the report digests, loading only numeric NPZ with allow_pickle=False. Use a new study ID for new data or changes.

### Files that matter

- `mira/` contains source. Start the latest analysis at `mira/unified/score960.py`, then model960, fingerprint944, transfer949, evaluate944, intake944 and veto961. Older pilots have dedicated modules.
- `runs/unified-931/` contains local classifier and data banks. Critical names include sessions944, validated944, sessions945, team949, fingerprint944, transfer949, conditional954, screen954, delta951, project953, strict956, receipt957, sol958, speech959, native959, control961, model960 and veto961 with .npz suffixes. This list is not the complete dependency closure. Some data are under data/work935, data/transfer932, data/current-v1 and data/unified-v1. Preserve all ignored data locally.
- `Start MIRA Neural Lab.cmd` opens the offline comparison. Its original selection uses 944 identities and 947 rejection. Expanded uses 949. Neither runs 960 or 961. Other Start MIRA launchers cover older modes. The paired prompts HTML is a separate manual aid. Inspect them before using them on another machine.
- `reports/` holds measured evidence and machine-readable counts. `research/` holds protocols, controls, source reviews and caveats. `docs/` holds guides and decisions. `catalogue/` and `configs/` retain the original designs. `tests/` contains regression tests. `.agents/skills/` and `.codex/agents/` hold historical project-specific review guides and role definitions. Read them as project context and respect the receiving environment's own instructions. They do not authorize spending or external access.

## What the next agent should tackle

The user's last technical request was to maximize real-world one-reply accuracy, especially GPT and Gemini, preserve Claude gains and reject completely new models without sacrificing known coverage, at zero cost and with clean storage. The immediate request was transfer. No new research is authorized by this document alone beyond the user's instructions.

1. Separate the two failures. Measure exact ranking on knowns independently of rejection. For Sol, all three correct guesses get vetoed. For Neon, improving the screen cannot recover any of the three misses. Plot retention and retained accuracy by source and exact model before modifying anything.
2. Prioritize independently licensed, original final answers from multiple unrelated real projects per GPT and Gemini version. Require immutable version IDs on actual completed answers, matching provider metadata, clear reuse rights and safe content. Separate requested-only, session-only, app-only, incomplete and transformed examples. Avoid most web collection shortcuts. Keep 953–958 as exposed transfer diagnostics. For genuine confirmation reserve new owners, times, tasks and outside families before any fitting.
3. Consider a predeclared comparison of cross-source training against simple sparse and neural baselines, with distinct task, owner, language, length and wrapper controls. Investigate why the new source hurts prior external results. Check refusal style, prompt templates and date aliases. Never pass the answer's origin or class list as an inference hint. Report confidence intervals grouped at the source of dependence and minimum per-version recall.
4. Rework open-set evaluation. Keep outside families and near-sibling versions separate. Evaluate false acceptance at matched known coverage and correct retention, calibration, risk versus coverage and low-confidence abstention. Do not repeatedly tune against the four exposed 959 outsiders. Require independent replication before promotion. Optional multi-response probes should be an explicit fallback.
5. Document costs, test results, storage, AI assistance, decisions and negative outcomes. Update STATUS and use focused commits. Give the user clear numbers and limits. No invented percentage to completion or claims that the 0% issue is solved.

**Transfer boundary.** The portable package is a source and evidence snapshot. It contains the latest tracked tree, commit descriptions, project briefs and a file inventory. It excludes Git internals, local model banks, individual examples, private datasets, environments and credentials. It does not contain an exhaustive transcript of every chat or tool call. Historical user briefs can conflict. Later user instructions and current workspace rules take priority. No information has been sent to another agent or service as part of packaging.
