# Frontier Lab • 21 December 2026

[Open Frontier Lab](../Start%20MIRA%20Frontier%20Lab.cmd) · [All results and model coverage](current-tables.md) · [Input audit](current-input.json) · [Initial design](../research/current.md) · [Agreement follow-up](../research/current-consensus.md)

## Decision

Keep this as a separate private experiment. Use **Family check** for a single pasted nonprivate reply, without question, speaker, model selector or hidden reasoning. The check can abstain. Its scope is GPT, Claude and Gemini. It cannot verify the release. Both version modes force a guess. Only use a version panel when you independently know the true candidate is on its list. Do not select a panel after seeing which answer you prefer.

We verified 5,180 new attempts across five studies, including other models used as controls. Of those, 5,097 supplied usable answers. These are benchmark and research responses. We did not get a new representative sample of private user chats. We did not call any commercial model service. No prior lab or sealed test was modified.

The evaluation includes 20 distinct target text labels. Nine appear in at least one exact training panel. There is no unified 20-way classifier. Check [OpenAI](https://developers.openai.com/api/docs/models), [Anthropic](https://platform.claude.com/docs/en/models/overview) and [Google](https://aistudio.google.com/docs/models) for current availability. This is a bounded text inventory. Gemini Helium is listed under the Gemini 4 section with a separate ID and lacks verified examples here. Live, speech, translation, specialized deployment configurations and private models are untested. Google describes redirection of deprecated Argon requests to Carbon. Historic reported labels are retained without asserting the backend. A release string, effort label and application name give different kinds of evidence.

## Exact release checks

* Four candidates are GPT-6.3 Astra, Claude Opus 5.5, Claude Fable 5.2 and Gemini 4 Neon. We fitted 600 December 20 responses to 150 matched items, with one answer per prediction. The held-out fourth section scored 90/96. Leaving out each of the three training sections in turn gave 201/216, 163/224 and 47/160. Small differences in task format can dominate.
* On the independent science comparison the fixed ensemble scored 63/96 on 24 fully answered questions versus 52/96 for word features. The paired difference was +11.46 percentage points with a 95% interval from +3.13 to +19.79, resampling questions. The character control alone scored 75/96, the highest observed result on this subset. No method was switched after seeing this. The ensemble identified only 6/24 Fable answers. The uncertainty interval is conditional on complete cases, fixed training and independent questions.
* Counting all 46 science questions, including 33 unusable answers among 184 attempts, the ensemble got 101/184. The character control got 118/184. Across all 20 science settings, 49 attempts lacked an answer and 34 further rows failed input screening. We did not silently truncate. On ten independent structured forms per candidate the ensemble got 11/40.
* The six-candidate panel covers GPT-6 Luna, GPT-6.1 Sol, Claude Opus 5.5, Sonnet 5.5, Haiku 5.5 and Gemini 4 Argon. It got 106/252 across five held-out writing categories and only 10/60 on forms, equal to uniform chance. These are 14 writing tasks with repeats. Related source passages can cross categories. The December writing round shares prompts, so its two overlapping four-panel labels are a transfer diagnostic only.

[Full exact results](current-exact.json) include all three scratch network seeds. The prescribed 80 epochs triggered convergence warnings. Scores reflect that fixed budget. No optimality or novelty claim.

## Unknown rejection and real replies

Restricting the earlier five scores to three allowed families changes the baseline. The new classifier improved forced family macro recall from 41.9% to 74.6% on the exposed SENSUS tutoring set. On historical shared chats it fell from 87.8% to 78.8%. Its first strict gate accepted 490/600 Grok replies. Calibration on Llama, Mistral and Gemma did not generalize to Grok. [First gate and scores](current-family.json).

The [exploratory conservative rule](current-consensus.json) requires agreement and both scores at least 0.879824. This number is a cutoff, never a probability guarantee. The historical chat check returned a name on 157/731 known replies (21.5%) and got 153 of them right (97.5% among those accepted, 20.9% correct per attempt). It accepted 131/600 Grok replies (21.8%). The old ranking accepted 255 at equal known retention with the same 153 correct known decisions. This comparison uses a test-specific reference threshold and cannot be deployed as calibrated performance. Grok passed about as often as a known chat. The filter is not a dependable unknown detector.

On tutoring it accepted 983/5,304 known replies, 981 correct, and 45/884 outside replies versus 42 for the matched reference. On science only 45 of 89 accepted were correct, and the strict rule returned no names on the 200 form attempts or 96 held-out choice replies. No single percentage describes arbitrary chat accuracy. A previously unseen GPT version can still pass as GPT. Every legacy replay and the second rejection study is exploratory.

## Sources and limits

* [LLM stock self-bias, poofeth and contributors](https://github.com/poofeth/llm-stock-self-bias), MIT. Only final text is scored. The fourth section lacks resolved-model fields. Financial choice tasks are narrow and repeated prompt structures can inflate performance.
* [hermes3000 Writing Benchmark, HybridAI GmbH](https://github.com/HybridAIOne/hermes3000-writing-benchmark), CC BY 4.0 data. October final and December Neon rounds. Kimi shares prompts with fitting, so the writing rejection diagnostic is confounded.
* [The Singularity Gate, Emirhan Sami Erkan](https://github.com/deathes/singularity-gate), CC BY 4.0 responses, evaluation only. No abstract or judge files. [TaxCalcBench, Column Tax](https://github.com/column-tax/tax-calc-bench), evaluation only. The initial whole-tree request was truncated. The rerun used only ten complete high, non-web panels visible in the pinned listing. These are highly structured returns. The local copies retain the upstream canary notices.
* [DeseretBench contributors](https://github.com/DeseretBenchDev/DeseretBench), CC BY-NC-SA 4.0, evaluation only. Claude-only known examples include pre-5 releases for family testing. Repeated versions and open models are grouped by question. No claims about individual beliefs or users.
* [AlpacaEval](https://github.com/tatsu-lab/alpaca_eval) supplies two additional Gemma settings on prior development and calibration prompts only. See [Conversation Lab](fresh.md) and [Diversity Lab](diverse.md) for inherited sources and masking. All reports use response text alone. There is no guarantee against hidden routing, template overlap, provider formatting, correlated errors or capture bias.

## Reproduction and next evidence

On this computer with original local private artifacts, run these modules from the repository root. The exact step resumes saved folds. The family and agreement steps check saved outcomes. The labs use local CPU inference, verified numeric arrays and no answer history.

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m mira.current.data
& $python -m mira.current.exact
& $python -m mira.current.family
& $python -m mira.current.consensus
& $python -m mira.current.tables
& $python -m unittest discover -s tests
```

For an isolated rebuild, acquire with the current.acquire module and arguments science choice essay writing forms background before data. See [pins and bounded downloader](../mira/current/acquire.py). The prior private inputs are required for a rebuild. Data and weights stay outside Git. AI-assisted implementation and independent review identified source confounding and poor transfers. The historic Phase 0 smoke audit still fails 2/12 usable blocks. The dependency check, 116 tests, old reproduction check, saved exact inference counts and hidden desktop control check passed.

The next priority is an independent set of dated, explicitly labeled, natural answers from each release on matched everyday requests. The [optional prompt](../docs/current-prompt.txt) is for one matched spot check per available model. Use a fresh conversation, record the displayed model separately and label automatic routing as unverified. One long reply counts as one sample. Do not train on these checks or mistake them for independent evidence of accuracy.
