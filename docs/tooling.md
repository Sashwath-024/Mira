# Capability review • 14 December 2026

Baseline main 3858a3a was clean. All eight original checks and the historical allocation reproduced. The 76-row snapshot is immutable. The original plan has no separate calibration partition, no family-level holdout, and no way to prove identity from a string in SQL. Retain it for historical arithmetic only.

## Local capabilities

The session exposes shell, Git, web research, Node, file patches, document and app integrations, task scheduling and four concurrent agent slots including the lead. Five user skills concern UI or motion. System skill creation, installation and OpenAI documentation are available. Bundled tools include office, PDF, visualization, computer use and plugin management. No dedicated HF, GitHub or Context7 MCP tool surfaced. The visible personal MCP heading was node_repl. No secrets inspected. The OpenAI Developers plugin is offered but not installed. Public documentation and local Git cover today's needs.

[Skill discovery](https://developers.openai.com/codex/skills) runs from the working directory up to the repository root. Open MIRA itself as a project for the nine .agents/skills entries. Restart the session if absent. [Project agents](https://developers.openai.com/codex/subagents) use individual TOMLs in .codex/agents. These files are definitions, not proof of registration in this already-running parent chat. No global configuration changed. Assign distinct writers per path. Use the lead for research direction and one independent reviewer per consequential change. Live model inventory includes GPT-6.3 Astra, 6.2 Astra and Sol, 6.1 Terra, 6 Astra, Sol and Luna, and 5.6 Luna. Inherit a suitable available model. Use high effort for decisions and review, medium for bounded analysis, scripts for repetition. Availability is session-specific. Agent roles inherit parent security settings. Keep sealed artifacts off this machine or under an independent custodian with separate access.

## External review

GitHub public repository metadata checked Dec 14. None archived. Dates below are last pushes in 2026, not evidence of reliability. This was a source and manifest screen, not a full security audit. No third-party plugin, hook or server was installed. No OAuth or personal token required. Recheck a pinned revision and transitive dependencies before enabling any executable integration.

| Project | License and push | Inspection and decision |
|---|---|---|
| [HF Skills](https://github.com/huggingface/skills) | Apache-2.0 Dec 11 | Reviewed [dataset workflow](https://github.com/huggingface/skills/blob/main/skills/huggingface-datasets/SKILL.md). Use public metadata before rows. Viewer requests expose dataset IDs and filters. Avoid Hub writes and remote Jobs. Local Transformers is sufficient. |
| [Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills) | MIT Dec 7 | [Critical thinking](https://github.com/K-Dense-AI/scientific-agent-skills/blob/main/skills/scientific-critical-thinking/SKILL.md) informed rival-explanation checks. Omit optional scripts, external services and domain packs. |
| [Science Superpowers](https://github.com/K-Dense-AI/science-superpowers) | MIT in LICENSE Sep 13 | JS extension and hooks overlap the research procedure. Adopt hypothesis and decision locks in text, avoid automatic hooks. |
| [Superpowers](https://github.com/obra/superpowers) | MIT Dec 12 | Reviewed [verification guidance](https://github.com/obra/superpowers/blob/main/skills/verification-before-completion/SKILL.md) and Node manifest. Use regression tests and fresh commands, avoid a second orchestration layer. |
| [Context7](https://github.com/upstash/context7) | MIT Dec 14 | npm MCP package 4.9.9 in source. Library queries leave the workspace. Prefer direct official docs. If necessary later, review dependencies and pin before [MCP setup](https://developers.openai.com/codex/mcp). |
| [GitHub MCP](https://github.com/github/github-mcp-server) | MIT Dec 14 | Go service uses GitHub API and authentication. Avoid remote repository permissions. Local Git plus anonymous public reads suffice. |
| [AutoResearch](https://github.com/karpathy/autoresearch) | README states MIT Mar 26 | Reviewed program.md, dependency manifest and GPU workflow. Do not run upstream preparation, training or unbounded loops. Retain controlled comparisons with an immutable evaluator. |
| [OpenAI Developers](https://developers.openai.com/learn/developers-codex-plugin) | official integration | Optional docs and configuration help. Current built-in manual and official web docs suffice. No API key needed. |

## Compute and libraries

Local CPU wheels are the reproducibility reference. Measured GPU is RTX 4050 Laptop with about 6 GB VRAM. A separate GPU environment can use [PyTorch's selector](https://pytorch.org/get-started/locally/). [Transformers](https://huggingface.co/docs/transformers/installation) loads local safetensors with remote code disabled. Use [scikit-learn](https://scikit-learn.org/stable/) for sparse classification, NumPy and SciPy for numerics, SQLite for provenance, JSON for small immutable reports and unittest for regression checks. Record actual resolved packages in the lock. Install only binary wheels. Keep training offline. No provider telemetry or raw output uploads needed.

[Colab](https://research.google.com/colaboratory/faq.html) offers variable free accelerators with a conditional maximum of 12 hours. No account capacity verified. [Kaggle](https://www.kaggle.com/docs/notebooks) quota was not verifiable from the public page. [Spaces](https://huggingface.co/docs/hub/spaces-overview) CPU Basic lists 2 cores, 16 GB memory and 50 GB ephemeral disk. No free dedicated GPU assumed. No cloud selected. Require account limits, data-transfer permission, private storage, zero-charge controls and a resume test first.

Defer Optuna until validation is stable, MLflow until local manifests are insufficient, DVC until immutable manifests become unwieldy, Parquet and Polars until scale warrants them, Tree-sitter until code experiments, Matplotlib until reporting, Hypothesis for complex invariants and BibTeX for submission. Avoid concurrent trackers and remote CI for private data.
