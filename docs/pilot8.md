# Trying MIRA locally

Double-click **Start MIRA.cmd** in the MIRA folder on this machine. Allow time for Python to load. No API account is required. This is an experimental comparison against ten local models.

1. Pick one model and keep its settings constant. Start a fresh chat for each question.
2. Click **Copy question**, send the exact text to the model and paste its full reply into MIRA. Use only replies you have permission to use. Avoid personal information.
3. Click **Use answer** and repeat for all eight questions. MIRA updates the shortlist after 1, 2, 4 and 8. The first name ranks highest. An insufficient similarity result means MIRA is declining to guess.
4. **New session** clears the current answers and switches question sets. MIRA does not transmit or write pasted answers to files. Your clipboard and the service you use to obtain replies have their own retention policies.

A shortlist can be wrong even when the name looks plausible. The tool cannot verify ChatGPT, Claude, Gemini or arbitrary online services. See [measured coverage and failure cases](../reports/pilot8.md).

| Label | Local instruction model |
|---|---|
| Smol360 | SmolLM2 360M |
| Qwen500, Qwen1500, Qwen7B | Qwen2.5 0.5B, 1.5B and 7B |
| Coder500, Coder1500, Coder7B | Qwen2.5 Coder 0.5B, 1.5B and 7B |
| LFM350, LFM700 | LFM2 350M and 700M |
| Granite2B | Granite 3.3 2B |

These are the specific Q4_K_M artifacts from [Pilot 6](pilot6.md). Source identities, templates and builds are recorded in the local study. The model and data files are private and absent from Git. Keep the project directory intact.

## Reproduction

Use the existing isolated Windows environment and the prior verified artifacts. Start from the project root. Network access is unnecessary. The original generation needs the checked local RTX 4050 runtime. Evaluation and prediction run on CPU.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pip check
& $py -m unittest discover -s tests
& $py -m mira.audit
& $py -m mira.pilot8.screen
& $py -m mira.pilot8.collect
& $py -m mira.pilot8.audit
& $py -m mira.pilot8.evaluate
& $py -m mira.pilot8.repeat
& $py -m mira.pilot8.predict --panel 28
& $py -m mira.pilot8.desktop
```

Use the existing study only for exact replay. Generation skips existing batches. A new study requires a fresh directory and receipts. The command-line predictor accepts the first 1, 2, 4 or 8 replies as a UTF-8 JSON array on standard input with --predict. Panel IDs 28 through 59 are supported. The locked experiment records both fusion and verifier outputs. The research preview follows the repeat decision and uses verifier scores only.
