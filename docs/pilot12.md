# MIRA 12 • Personal comparison

Double-click **Start MIRA 12.cmd** in the MIRA directory. This optional personal test uses only the existing local verifier. It does not sign in, invoke an API, collect a dataset, update weights or write replies to disk.

1. Use only services and answers you have permission to use. Keep the same model selection within each app. Avoid personal information.
2. Copy the question shown by MIRA and open a fresh chat with the indicated app. Paste just the visible reply into MIRA. Use a fresh chat every time, even for the same question.
3. Repeat for the second reference round and third test round. Nine replies total. The same question is deliberate. Do not choose the answers you like best or substitute a different model when a quota runs out.
4. The window shows the entered app and nearest reference group for three test replies. Ties stay unresolved. It has no unknown rejection, and a perfect score on three examples is weak evidence. Clear the session when finished.

A consumer app can change models, apply memory or reuse a response. This is a private comparison of outputs, not proof of an exact backend. The app and clipboard have their own policies. See [OpenAI terms](https://openai.com/policies/terms-of-use/), [Claude consumer terms](https://www.anthropic.com/legal/consumer-terms) and [Google terms](https://policies.google.com/terms). Keep the MIRA 10 launcher for local checkpoint identification.

## Reproduction

Use the MIRA root, the original private files and the isolated interpreter. No downloads or provider accounts are needed to replay the completed study. Only a new versioned study should collect new answers.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m unittest discover -s tests
& $py -m mira.pilot12.evaluate local
& $py -m mira.pilot12.evaluate ground
& $py -m mira.pilot12.evaluate psych
& $py -m mira.pilot12.shift
& $py -m mira.pilot12.manual
```

The local collector uses the Pilot 10 runtime and a Google-published Gemma artifact pinned in mira/pilot12/google.py. The repeated reference process checksum is in the private index. The secondary replay uses the two earlier manifests and four additional publisher conditions. Do not combine these data streams. [Study results](../reports/pilot12.md).
