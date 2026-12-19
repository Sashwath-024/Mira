# Pilot 11 replay

Open [the results viewer](../reports/pilot11.html) locally and choose the study and number of replies. It contains aggregate results only. It makes no requests and cannot identify an arbitrary chatbot.

The experiment uses private pinned projections and the original Pilot 8 model. To replay from the MIRA root on the project machine use the existing isolated interpreter.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m unittest discover -s tests
& $py -m mira.pilot11.evaluate
& $py -m mira.pilot11.sensitivity ground
& $py -m mira.pilot11.sensitivity psych
& $py -m mira.pilot11.dashboard
```

Reacquisition is separate and unnecessary for local replay. The read-only projection modules intake ground, intake psych and check require HTTPS to pinned public dataset revisions. Use python -m mira.pilot11 followed by the module suffix with a dot, for example `& $py -m mira.pilot11.intake ground`. The temporary Parquet bytes are projected in memory without reading a reasoning column. No repository code, remote model code or pickle is imported. [Apache Arrow](https://arrow.apache.org/docs/python/) is Apache 2.0 and installed only under data/pilot11-reader from a pinned binary for CPython 3.15 Windows x64. PyPI listed no direct dependencies or flagged vulnerabilities on inspection. No external service is needed to read a local file.

```powershell
& $py -m pip --isolated install --no-compile --disable-pip-version-check --no-deps --only-binary=:all: --require-hashes --target data/pilot11-reader -r research/pilot11-reader.txt
```

The two CC BY sources are credited in the [report](../reports/pilot11.md). Keep them separate from the model bank and production labels. Do not redistribute the raw projections. The published routes do not authorize hosted collection, certify provider identities or establish training permissions for other purposes.
