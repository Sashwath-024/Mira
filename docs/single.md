# Try MIRA with one reply

Double-click [Start MIRA One Reply.cmd](../Start%20MIRA%20One%20Reply.cmd) on this machine. Paste one full, nonprivate answer and choose **Compare reply**. Leave out the question, app name, screen controls and any private reasoning. The app runs locally with the fitted files on this computer. It does not retain replies or update weights. Use Clear before trying another answer.

**Read the result as a similarity ranking.** Four historical groups are available. The winner must come from that list even if you pasted an answer from a newer model, Gemini, or a human. Agreement among three methods cannot establish the source. Very short replies and below-threshold scores get no ranking. An inconclusive result does not establish an unknown model either. See [measured limitations](../reports/single.md).

## Optional personal check with two messages total

1. Choose **Copy optional 10-part prompt** or open the [text file](../mira/single/probe.txt). It fits several different tasks into one reply. A [smaller option](../mira/single/compact.txt) is available if responses get cut off.
2. Use the same prompt once in a fresh ChatGPT chat and once in a fresh Claude chat. Keep the model selector and date separately. If it says Auto, record Auto. Skip Gemini. No paid API or new plan is needed.
3. Compare the two visible replies one at a time. For a blind check, have someone shuffle the replies and keep the key until you record both rankings. Record incomplete answers and inconclusive rankings too.

Existing replies also work. Two replies are a demonstration. The ten sections of one answer share context and cannot be counted as ten independent training samples. No personal chat or screenshot is needed for fitting. Subscription names do not identify the serving checkpoint.

## Local verification

From the project directory, with the original private assets present, run these read-only checks.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m unittest discover -s tests
& $py -m pip check
& $py -m mira.single.verify
```

The verifier checks pinned data, split membership, model receipts, archived predictions, selected metrics, the paired interval, aggregate CSV and both local diagnostic collections. It uses no online services. Run after changes to the scoring pipeline. Do not optimize on these exposed examples.

The recorded build order under mira.single was acquire, external, data, encode, audit, net, evaluate, transfer, then additional and reject. The local probes used active, resume after transport timeout, probe, compact and compact_score. Use the pinned Pilot 11 Arrow reader, Pilot 6 BGE files and Pilot 10 local configuration for reconstruction in an isolated copy. Preserve original receipts and run directories. Training produces private weights that are deliberately absent from Git. Source checks, data use limits and estimates are in the [study](../reports/single.md).
