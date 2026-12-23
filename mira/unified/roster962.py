"""Labels and outside groups for study 962. See research/study962.md."""
KNOWN=("gpt-6-astra","gpt-6-luna","gpt-6-sol","gpt-6.1-sol","gpt-6.1-terra","gpt-6.2-astra","gpt-6.2-sol","gpt-6.3-astra",
 "claude-sonnet-5","claude-fable-5","claude-opus-5","claude-fable-5-1","claude-opus-5-5","claude-sonnet-5-5","claude-haiku-5-5",
 "claude-fable-5-2","claude-opus-5-6","claude-sonnet-5-6",
 "gemini-4-argon","gemini-4-carbon","gemini-4-hydrogen","gemini-4-neon","gemini-helium",
 "kimi-k3.1-pro","kimi-k3","kimi-k2.6","qwen4-35b-a3b","qwen4-max","qwen3.8-max-0902",
 "deepseek-v4.1-flash","deepseek-v4.1-flash-1017","deepseek-v4.1-flash-1214")
FAMILIES=("gpt","claude","gemini","kimi","qwen","deepseek")
FAMILY=tuple(next(i for i,f in enumerate(FAMILIES) if m.startswith(f)) for m in KNOWN)
NEG_TRAIN=("openai/gpt-5.6-sol","openai/gpt-5.5","openai/gpt-oss-120b","google/gemini-3.8-flash","google/gemini-3.6-flash",
 "google/gemma-4-31b-it","anthropic/claude-sonnet-4.6","moonshotai/kimi-k2.5","qwen/qwen3.7-max","deepseek/deepseek-v4-pro",
 "deepseek/deepseek-v3.2","x-ai/grok-4.6","x-ai/grok-4.3","z-ai/glm-5.3-flash","z-ai/glm-5.1","mistralai/mistral-large-4-0",
 "mistralai/mistral-medium-3.1-2508","nvidia/nemotron-3.5-lightning","meta-llama/llama-4-maverick")
NEG_CAL=("openai/gpt-5.6-luna","minimax/minimax-m2.7","qwen/qwen3.8-27b","deepseek/deepseek-v4-flash","mistralai/mistral-5-nano")
NEW_FAMILY=("meta/muse-wonder","meta/muse-glimmer-1.5","amazon/ergo-1.0","tencent/hy4","prime-intellect/intellect-4")
SIBLING=("openai/gpt-5.6-terra","anthropic/claude-opus-4.8","google/gemini-3.7-flash","moonshotai/kimi-k2-thinking",
 "qwen/qwen3.8-flash","deepseek/deepseek-v4-pro-0813","x-ai/grok-4.7","z-ai/glm-5.4")
# Named now, downloaded only after one system is frozen.
CONFIRM=("meta/muse-ember","tencent/hy4-flash","amazon/nova-premier-v1","mistralai/mistral-5-flash","x-ai/grok-4.5",
 "qwen/qwen3.7-plus","deepseek/deepseek-v4-flash-0731","z-ai/glm-5.2")
# Study 967, downloaded only after its rule is frozen.
CONFIRM2=("stepfun/step-5","xiaomi/mimo-v2.6-pro","thinkingmachines/inkling-2-small","inclusionai/ling-3.2-flash","minimax/minimax-m4",
 "bytedance-seed/seed-2-1-turbo","qwen/qwen3.7-flash","meta/muse-spark-1.3","baidu/ernie-5.5-flash-preview","nvidia/nemotron-3.5-super-vl")
# Study 968. Cal makers are absent from the training list. CONFIRM3 makers appear nowhere else.
MAKER_TRAIN=("xiaomi/mimo-v2.6-pro","xiaomi/mimo-v2.5-pro","xiaomi/mimo-v2-flash","baidu/ernie-5.5-flash-preview","baidu/ernie-4.5-300b-a47b","bytedance-seed/seed-2-1-turbo",
 "bytedance-seed/seed-2.0-mini","minimax/minimax-m4","minimax/minimax-m3.1-flash","minimax/minimax-m3","nvidia/nemotron-3.5-super-vl","nvidia/nemotron-3-ultra-550b-a55b",
 "qwen/qwen3.7-flash","qwen/qwen3.6-plus","qwen/qwen3.5-397b-a17b","arcee-ai/trinity-large-preview","poolside/laguna-m.1","mistralai/mistral-medium-3.5-2604","mistralai/mistral-small-2603",
 "google/gemini-3.5-flash","google/gemini-3.1-pro-preview","google/gemma-4-26b-a4b-it","openai/gpt-5.4","openai/gpt-5.4-mini","openai/gpt-5.3-chat","anthropic/claude-opus-4.7",
 "anthropic/claude-haiku-4.5","x-ai/grok-4.20-beta","z-ai/glm-5.3","z-ai/glm-5-turbo","moonshotai/kimi-k2-0905","deepseek/deepseek-v3.1")
MAKER_CAL=("stepfun/step-5","stepfun/step-3.7-flash","thinkingmachines/inkling-2-small","thinkingmachines/inkling-64k","inclusionai/ling-3.2-flash","inclusionai/ling-3.0-flash",
 "microsoft/phi-4","allenai/olmo-3.1-32b-think","nousresearch/hermes-4-405b")
CONFIRM3=("inception/mercury-3","meituan/longcat-2.0","reflection/beam-1.0-501b-a23b","motif-technologies/motif-3","kt/midm-k-3.0-pro","upstage/solar-mini-4-5",
 "ibm-granite/granite-4.2-8b","liquid/lfm-2.5-24b-a2b","ricursiveai/ripple-65b-preview")
# Study 969, downloaded only after its rule is frozen. The first ten are older or smaller releases of listed companies.
CONFIRM4=("openai/gpt-4.5-preview","openai/o1","anthropic/claude-3-opus-20240229","google/gemini-2.5-flash-lite","google/gemini-1.5-pro-002","moonshotai/kimi-linear-48b-a3b-instruct",
 "qwen/qwen3-next-80b-a3b-instruct","qwen/qwen3.5-122b-a10b","deepseek/deepseek-v3.1-terminus","deepseek/deepseek-r1-0528",
 "rekaai/reka-flash-3","compactifai/quasar-438b","arcee-ai/trinity-mini","amazon/nova-2-lite-v1","thudm/glm-4-32b-0414")
