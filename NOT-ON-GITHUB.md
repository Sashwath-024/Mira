# What is not on GitHub

The owner's folder was compared with this repository, file by file, on 25 December 2026. All code, plans, reports, tests and notes are here. Run logs and small result files are now in [archive](archive/README.md).

About 42 GB stays out. Most of it can be downloaded or rebuilt. This page says what it is, why it is out and how to get it.

## Download again

| What | Size | How |
|---|---|---|
| Python packages (`.venv`, `data/atlas-gpu`, `data/pilot11-reader`) | 4.5 GB | Too big, and made for one computer. Python 3.15, then `pip install -r requirements-win-cpu.txt`. For a graphics card, PyTorch 2.15.0 (cu132 build). For parquet files, `pyarrow` 26.0.1 |
| The two starting text readers, ModernBERT base and large | 2.2 GB | `python -m mira.fetch_public reader large-reader` |
| Open chats used in study 994 | 0.2 GB | `python -m mira.fetch_public chats` |
| Film answers copied from real apps, study 992 | 4 MB | `python -m mira.fetch_public app-answers`. For testing only, never for training |
| Small open AI models used in the early pilots | 3.5 GB | The `assets` and `encoder` modules of each pilot. See [storage](docs/storage.md) |

`fetch_public` is plain Python. It checks every file against the owner's copy. The LinkedIn drafts are in the group `sealed`. **Please do not open them.** They are an unused test for study 996.

## Rebuild from public sources

| What | Size | How |
|---|---|---|
| Replies collected from public datasets | 3.3 GB | `python -m mira.unified.collect962`, then `963`, `965`, `966`, `969`, `970`, `972` and `990`. Each one downloads fixed versions. These steps have not been tried from an empty folder, and a source can disappear |
| Kaggle files for studies 991 and 992 | 0.3 GB, part of the above | Needs a free Kaggle login. `crtproduction/name-that-llm-open-pool` v23, `alisheryusufov/name-that-llm-13k-api-responses-with-provenance` v1 and `jamesweatherhead/name-that-llm-18-model-verified-corpus` v2. The expected names and checksums are in `collect991.py` and `collect992.py`. The third is a sealed test: never train on it |
| Number tables made from those replies | 11.2 GB | The `bank` and `collect` modules make them. Many are over GitHub's 100 MB limit |

**Why they are out.** The sources have different licences. Some don't allow commercial use, some ask that the text is never used for training, and app answers fall under each app's terms. Some session logs may also hold other people's details. Linking to the source is safer than copying it here.

## Only on the owner's computer

| What | Size | Why, and what to do |
|---|---|---|
| Our trained text readers | 8.9 GB | 0.6 to 1.1 GB each, over GitHub's limit, and made from the texts above. Ask the owner, who may share them privately. They can also be trained again with the `encoder` modules once the texts are rebuilt |
| Our other trained models | 1 GB | Same reason. They are in `runs`, and come from the `net`, `train962` and `company969` modules |
| Half-way saves from training | 7.1 GB | Only useful for continuing a stopped run. All of these runs are finished |
| Early pilot answers, made with small open models | 0.2 GB | The project's rule was to keep them private. The `collect` modules of each pilot make new ones |
| Old Git history | 6 MB | It holds the owner's personal details. The same commits are here with those removed, and [commit-map.csv](docs/commit-map.csv) links old and new |
| Lists of search results and dataset cards | 2 MB | Other people's text, some with email addresses |
| The log of study 996 | 6 kB | The study is paused and has no result yet |

## What this means for a new helper

You can read everything, use Ask mode and run its tests. To use the text readers you need the trained files from the owner. To score with the full system you also need the number tables, which come from the rebuilt texts.

No passwords or access keys were found in the files that were added.
