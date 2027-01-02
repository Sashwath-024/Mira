# Start here

For anyone joining MIRA, and for the AI helping them. Last updated 31 December 2026.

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
- [GPT-6.2 Sol and Astra](reports/study1203.md) in ChatGPT's Work mode, and [Gemini Hydrogen](reports/study1202.md) in Antigravity: all three exact from three replies together.
- [Qwen](reports/study1200.md): not completed. Most replies ran far too long, and the two that counted came out as unknown.
- [Four older Claude models](reports/study1209.md) in the Claude app: mixed. Opus 5.5 and Sonnet 5.5 were exact from three replies, Opus 5 and Sonnet 5 came out as unknown.
- [All real-chat tests together](reports/study1209.md): 27 of 47 single replies right, one wrong name. **That no longer meets our "good enough to rely on" mark**, which needs two thirds. With three replies together, 10 of 13 models are right and none wrong.
- Not fairly tested yet: Claude Fable 5.2, Gemini 4 Neon, Argon and Carbon, GPT-6.3 Astra and several others.
- Replies with more than 400 numbers now get a warning. The public page may still be an older version without it.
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

You can use Ask mode, run its tests and do jobs 1 to 3 below without any of this. Older run logs and result files are in [archive](archive/README.md).

## Good next jobs

The owner is already working on Kimi, on the test of Gemini 4 Argon, Gemini 4 Carbon and GPT-6.3 Astra, and on reading ordinary replies (study 996). These jobs don't overlap with that.

**1. Test Claude Fable 5.2 in the normal Claude app.** This matters most, but it is paused until someone has the model. Someone who has Fable 5.2 opens three new chats by hand. The rules and a message to send them are ready in [study 1206](research/study1206.md). A try inside Claude Code was refused because it needs paid credits (study 1205).

**2. Test Gemini 4 Neon.** Nice to have, and also paused until someone has it. Three new chats, in any app that shows the name Neon.

**3. Try the Argon and Carbon questions.** Three ordinary questions, the scoring and the pass marks are ready (study 1201, `research/study1201.md`). They need a Gemini menu that shows both Argon and Carbon by name. The free site doesn't. In practice on public data one reply was right 76% of the time, just under the 80% pass mark, so it may fail. Agree with the owner first, who is also testing these two.

**4. Find Qwen examples we may learn from.** MIRA doesn't recognise Qwen yet ([1200](reports/study1200.md)). More app tests won't fix that. It needs number lists from a source whose terms allow using them for teaching. Started for Qwen4 35B, which is free to download. The first run was not completed ([study 1207](reports/study1207.md)): Qwen keeps to 300 numbers only with thinking on, so [study 1208](research/study1208.md) uses that. Qwen4 Max and Qwen3.8 Max still need a source.

**5. Test the older Claude models.** Opus 5, Opus 5.5, Sonnet 5 and Sonnet 5.5 in the normal Claude app. **Done, with a mixed result** ([study 1209](reports/study1209.md)). Please don't repeat it. MIRA needs better examples of Sonnet 5.

**6. The other untested models.** Also taken, by the same partner (2 January 2027): GPT-6 Astra, GPT-6 Sol, GPT-6.1 Terra, Claude Fable 5 and 5.1, the three DeepSeek V4.1 Flash versions, and finding a way forward for Qwen4 Max and Qwen3.8 Max. Rules are ready for the two Qwen Max models and DeepSeek 1214 ([study 1210](research/study1210.md)). Each of the others needs an app that shows the exact model name, and its rules must be locked before the first chat.

For any test:

- Only use an app that shows the model's name. For jobs 1 and 2, use the page's question unchanged, in a new chat each time, three replies per model.
- Write down the app, the model name and the thinking setting.
- Before anyone collects a reply, write and commit which replies count and what would be a pass, as in [this example](research/study1203.md). Score once and report every result, good or bad.

**Already done, so please don't repeat:** GPT-6.2 Sol and Astra (1203), Gemini Hydrogen (1202), the Qwen app test (1200), and the warning for replies that are far too long.

## Working together

- Use your own branch and open a pull request. Please don't push to `main`.
- Number your studies from **1200** upwards, so they don't clash with ours.
- Never put raw replies, number lists, passwords, keys or personal details in GitHub. This repository is public.
- Spend nothing without the owner's approval, and don't automate Arena.
- Set the pass mark before you look at a score, and never use the same replies for teaching and testing.
- Say plainly when something fails. That is useful too.
- `HANDOFF.md` and most links in the README describe older stages.
