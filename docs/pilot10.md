# MIRA 10 • Local guide

Double-click **Start MIRA 10.cmd** in the project folder. The launcher needs this machine's private reference banks, model arrays and project environment. It does not load the large chat models for ordinary identification. No API key is needed.

1. Choose **Ten models** for a preliminary ranking after four replies, with a second check after eight. If the source could be outside the list, use all eight. A decline means MIRA lacks sufficient evidence.
2. Choose **Expanded lab** to include local gpt-oss-20b and Qwen3.5-4B. This mode always ranks three candidates after four replies. It cannot detect an unknown. Check **Candidates** for the list.
3. Copy each question exactly. Start a fresh chat with the same source and settings each time. Paste the entire visible response and select **Use reply**. Do not paste private reasoning or personal data.
4. **New questions** clears the session. The interface handles answers in memory and makes no network requests. Your system clipboard and any external chatbot have separate policies.

[What the measurements mean](../reports/pilot10.md). The model ranks local configurations, without claiming to prove the identity of online products.

## Replay for developers

Use the existing MIRA environment. The original data, reference indexes, checkpoints and frozen receipts are required. Keep the original collection immutable and do any fresh study in a separate version.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m unittest discover -s tests
& $py -m mira.pilot10.rank
& $py -m mira.pilot10.evaluate
& $py -m mira.pilot10.expand open qwen both
& $py -m mira.pilot10.retest
& $py -m mira.pilot10.desktop
```

The acquisition modules are assets, qwen_asset, collect, oss, qwen and repeat under mira.pilot10. The two new sources require their separate --screen runs before collection. Each source checks file digests and uses the pinned llama.cpp server on authenticated loopback. Only one GPU collection runs at a time. A new download is unnecessary for desktop use. Do not distribute private answers or weights.
