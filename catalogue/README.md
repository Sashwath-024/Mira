# Agent catalogue • observed 14 December 2026

Source and attribution — LMArena, [leaderboard-dataset](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/viewer/agent/latest), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Selected agent / latest / overall, publication date 2026-12-12. Retained rank, model_name as arena_label, organization and license. Removed performance fields, added MIRA analysis. Cross-check against [overall index](https://arena.ai/leaderboard/agent). No session data. Use this licensed dataset for refreshes, never automate Arena. Freeze a new file per publication and review additions, retirements and aliases before merging. Rank is snapshot-local.

## How to use the CSV

* arena_label is the published identifier. No private backend ID is known. Family and version labels are lexical groupings. Treat 20260813 as a version tag and NVFP4 as precision. Empty means unverified or unspecified, never zero, default effort or unavailable. Release date is for the associated checkpoint where verified, not deployment. No date inferred from a router listing or string.
* router_candidate and token rates come from the public [OpenRouter model list](https://openrouter.ai/api/v1/models) on Dec 14. USD per million prompt/completion tokens, excluding fees, cache, special tiers and tools. Discovery only. Prices can be provider minima. A matching string cannot establish checkpoint, quantization, effort, privileges, or actual availability. A free lead may use a different service from the priced route. No substitutions for missing configurations.
* weight_lead is a repository to investigate from that listing or linked cards below. It is not a license determination. Arena license describes the listed model, independent of the snapshot license. In particular, check Hy4 and GLM-5.4 against their actual artifacts before interpreting conflicting proprietary and repository signals. Require a revision hash, artifact license, inference template and precision for a local label.
* official_api_candidate is populated selectively from provider documentation. Absence means direct ID not established in this pass. All rows remain on hold for collection, training and publication. Ground truth means a validated record in MIRA-DB. See [access review](../reports/phase-0.md) for separate gates.

## Evidence by organization

| Scope | Reference and decision |
|---|---|
| OpenAI | [Models](https://developers.openai.com/api/docs/models) and [rates](https://developers.openai.com/api/docs/pricing). Distinguish standard, Pro and service tiers. Luna supplies three effort targets, not three model names. |
| Anthropic | [IDs](https://platform.claude.com/docs/en/models/overview) and [lifecycle](https://platform.claude.com/docs/en/about-claude/model-deprecations). Check access and effort separately. |
| Google | [Thinking levels](https://ai.google.dev/gemini-api/docs/thinking) and [direct pricing](https://ai.google.dev/gemini-api/docs/pricing). Do not carry an old Flash free tier forward. |
| Meta | [Model IDs](https://dev.meta.ai/docs/choose-a-model) and [Wonder Full restriction](https://dev.meta.ai/docs/muse-wonder). Exclude contributor variants. |
| DeepSeek | [Alias table](https://api-docs.deepseek.com/quick_start/pricing/). Flash and Pro mapped to 1017 and 0813 at review. Recheck each run. |
| xAI and Mistral | [Grok](https://docs.x.ai/developers/pricing) and [Mistral](https://docs.mistral.ai/models). Verify short-context rates and deprecation status. |
| Thinking Machines and Alibaba | [Tinker IDs and retirement dates](https://tinker-docs.thinkingmachines.ai/tinker/models/models_and_pricing/), [Mini](https://huggingface.co/thinkingmachines/Inkling-2-Mini), [Qwen4](https://huggingface.co/Qwen/Qwen4-35B-A3B), [Flash Next](https://huggingface.co/Qwen/Qwen3.8-Flash-Next). Tinker sampling IDs are distinct from chat endpoints. |
| NVIDIA, StepFun | [Ultra model card](https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Ultra-550B-A55B-BF16) and [Preview reference](https://build.nvidia.com/stepfun-ai/step-5-preview/apireference). Check hosted terms separately. |
| Tencent, Xiaomi | [Hy3](https://huggingface.co/tencent/Hy3), [MiMo V2.5 Pro](https://huggingface.co/XiaomiMiMo/MiMo-V2.5-Pro). Check RL variants separately. |
| MiniMax, Moonshot, Z.ai, Amazon, Reflection, Upstage | Router evidence only for proposed API routes. Check underlying provider, artifact and any custom license. |
| Synlan | No verified route. Exclude pending first-party evidence. |
