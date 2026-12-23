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
