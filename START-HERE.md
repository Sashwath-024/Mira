# Start here

For anyone joining MIRA, and for the AI helping them. Last updated 25 December 2026.

## The goal

Tell which AI wrote a reply, down to the exact version: recent GPT, Claude and Gemini models, and the latest three each from Kimi, Qwen and DeepSeek. That is 32 models. If MIRA isn't sure, it should say so.

There are two ways in:

1. **You can ask the AI something** (Ask mode). This works.
2. **You only have a reply it wrote.** This can sometimes give the company, but not the version.

## Try it (no install)

Open the [Ask mode page](https://claude.ai/artifact/GxWqvbkX4L4XZAU7GSpofW). Copy its question into three new chats with an AI and paste the three replies back.

## If you are new to this

1. Get a copy of this repository. If the owner added you as a collaborator, you can use it directly. Otherwise press **Fork** on GitHub.
2. Open it in Claude Code, copy the prompt in [FRIEND-PROMPT.md](FRIEND-PROMPT.md) and send it. It explains the whole project to your Claude.

## What works

Ask mode asks for 300 numbers from 1 to 355. Every AI has favourite numbers, and the pattern gives it away.

- [Fair test in real chats](reports/study1106.md), 25 December: with three replies each, 5 of 6 models were named exactly and none wrongly. Kimi K3.1 Pro came out as unknown.
- Not fairly tested yet: Gemini 4 Argon and Carbon, GPT-6.3 Astra, Qwen and most others.
- The code is in `mira/ask`. The live rules are in `decide978.py` and the live model is `page/model.json`.

To score replies on your computer you need Python and numpy. Put one reply on each line of a text file, all from the same AI:

```
python -m mira.ask.decide978 name replies.txt
```

To see the page itself, run `python -m http.server` inside `mira/ask/page` and open the address it prints.

## What failed, so please don't repeat it

| Tried | What happened | Report |
|---|---|---|
| Exact version from ordinary replies | Good in places it had seen, near chance in new ones. Reading 20 replies didn't help | [1103](reports/study1103.md) |
| More training text from the same publishers | Learned the publisher, not the AI | [970](reports/study970.md), [994](reports/study994.md) |
| A larger text reader | About 2 points better, and more wrong names for AIs not on the list | [992](reports/study992.md) |
| Training a filter on AIs not on the list | Worked at home, not in new places | [1103, part 4](reports/study1103.md) |
| One small language model per company | Almost no gain | [987](reports/study987.md) |
| A quiz of rare facts | Couldn't separate the newest GPT versions | [983](reports/study983.md) |

One trap to know about: curly and straight quote marks fooled MIRA into calling Claude GPT ([994](reports/study994.md), [995](reports/study995.md)). Always check that a clue comes from the AI and not from the app or website.

The full plan, with pass marks, is in [goal1106](research/goal1106.md).

## What is not on GitHub, and why

The full list, with sizes and how to get each thing, is in [NOT-ON-GITHUB.md](NOT-ON-GITHUB.md). In short:

- **Collected replies and training text.** The sources have different licences, so this repository links to them instead. Most can be collected again with the scripts listed there, but nobody has tried that from an empty folder yet.
- **Big public downloads.** `python -m mira.fetch_public reader` gets the starting text reader, and `chats` and `app-answers` get two sets of public replies. The app answers are for testing only.
- **Our trained models.** They are too big for GitHub and not in this repository.
- **Number lists collected by hand.** They are private, and some are kept as tests.
- **The table Ask mode was trained on.** Most of it can be rebuilt with `mira/ask/pool977.py` from public MIT-licensed lists: [Dubias](https://github.com/Ikaleio/dubias) (567fb2bf8c38, plus its separate collections), [ModelTrace](https://github.com/xqy2006/ModelTrace) (9dfc8ae9e6a1) and [Chanshui](https://github.com/kiss-kedaya/chanshui) (114d197). The Kimi lists added by hand can't, so a rebuilt model will differ a little from the live one.

**Never run `python -m mira.fetch_public sealed`.** It downloads the unused final test for study 996, and a test that someone has read is spoiled.

You can use Ask mode, run its tests and do the three jobs below without any of this. Older run logs and result files are in [archive](archive/README.md).

## Good next jobs

The owner is already working on Kimi, on the test of Gemini 4 Argon, Gemini 4 Carbon and GPT-6.3 Astra, and on reading ordinary replies (study 996). These jobs don't overlap with that.

**1. Test AIs the owner can't open.** Best for a beginner. Qwen matters most. Also useful: GPT-6.2 Sol, GPT-6.2 Astra, Claude Fable 5.2 and Gemini 4 Neon.
   - Only use an app that shows the model's name. Use the page's question unchanged, in a new chat each time, three replies per model.
   - Write down the app, the model name and the thinking setting.
   - Before scoring, write which replies count and what would be a pass, as in [this example](research/study1106.md). Score once and report every result, good or bad.

**2. Build the twin questions.** Three ordinary questions split Gemini 4 Argon from Carbon better than numbers did, on benchmark data only. Nobody has tried it in a real app. Start from [1103, part 3](reports/study1103.md), `mira/unified/fixed1103.py` and `pick1105.py`, which use the public MIT-licensed [BullshitBench](https://github.com/petergpt/bullshit-benchmark). Pass: 8 in 10 single app replies on the right side. Drop it under 65 in 100.

**3. Warn about replies that ignore the question.** Some AIs run on past 1,000 numbers, and one such reply got a wrong company. Make the page and `decide978.py` warn when a reply is far too long, and add a test. Choose the limit without using the replies in study 1106.

## Working together

- Use your own branch and open a pull request. Please don't push to `main`.
- Number your studies from **1200** upwards, so they don't clash with ours.
- Never put raw replies, number lists, passwords, keys or personal details in GitHub. This repository is public.
- Spend nothing without the owner's approval, and don't automate Arena.
- Set the pass mark before you look at a score, and never use the same replies for teaching and testing.
- Say plainly when something fails. That is useful too.
- `HANDOFF.md` and most links in the README describe older stages.
