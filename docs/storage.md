# Local storage and replay

Run launchers from the repository root with the existing environment. Earlier pilots generated reference answers with public GGUF files. The apps read saved answers and classifier weights. Some original audits also check the bytes of the generators. Restore the corresponding checkpoint before running those audits or collecting new samples. Restoring downloads requires internet and sufficient space for both parts and assembled files. Upstream availability can change.

Use the project interpreter with the module for the needed group only.

| Generator group | Command |
|---|---|
| Pilot 4 additions | .venv\Scripts\python.exe -m mira.pilot4.assets |
| Pilot 5 coder | .venv\Scripts\python.exe -m mira.pilot5.large |
| Pilot 6 Qwen shards and TinyLlama | .venv\Scripts\python.exe -m mira.pilot6.assets |
| Pilot 7 holdouts | .venv\Scripts\python.exe -m mira.pilot7.assets |
| Pilot 9 additions | .venv\Scripts\python.exe -m mira.pilot9.assets |
| Pilot 10 OSS | .venv\Scripts\python.exe -m mira.pilot10.assets |
| Pilot 10 Qwen | .venv\Scripts\python.exe -m mira.pilot10.qwen_asset |
| Pilot 12 Gemma | .venv\Scripts\python.exe -m mira.pilot12.google |

Use the standard Pilot 6 assets module for fresh downloads. The historical recovery script expected temporary partial files specific to an interrupted transfer. Keep source pins in Git. Always compare assembled hashes before retiring any partial files. Check that no active download is using them. Avoid bulk deletion under data or runs. Review all new big files before finishing an experiment and keep temporary projections in memory where practical.
