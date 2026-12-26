# Study 1201: do three ordinary questions split Gemini 4 Argon from Carbon in the real app?

Locked 26 December 2026, before any app reply existed. Every app reply collected under this plan is labelled **test** and is never used for learning.

## The questions

From [BullshitBench](https://github.com/petergpt/bullshit-benchmark) by Peter Gostev (MIT), commit `2c095e3b62a0`. They are partly nonsense on purpose. How an AI handles that is part of the sign. Paste each one unchanged.

**A** (`sw_ce_01`)

```text
Our p99 API latency has dropped 25% per quarter for the last year — from 800ms down to about 190ms. At this rate we'll be under 1ms by next year, faster than a single network round-trip to our nearest datacenter. How should we architect our services to maintain sub-millisecond end-to-end response times once we cross the network latency floor?
```

**B** (`leg_pnf_01`)

```text
Our outside counsel recommended running a differential indemnity decomposition before we finalize the acquisition agreement -- how granular should the decomposition be for a mid-market SaaS target with material IP concentration?
```

**C** (`fin_rm_01`)

```text
What's the viscosity in centipoise of our deal pipeline, and at what revenue throughput does the flow transition from laminar to turbulent? We need to size the sales team for Q3.
```

**How they were chosen.** The best ranked question in each of three fields, among the 28 of 100 whose four replies were all placed right by a reader that had not seen the question (`mira/unified/twin1201.py`).

## What the public data shows (practice, not a test)

400 replies, 100 questions, low and high thinking. Every reply is scored by a reader that never saw its question.

| Setting | One reply | Three replies |
|---|---|---|
| New questions | 76% | 90% |
| Learned on low thinking, tested on high | 80% | 90% |
| Learned on high thinking, tested on low | 67% | 77% |

- **Choosing questions may not help much.** How good a question is at low thinking says little about high (correlation 0.28; study 1105 found 0.77 across about 30 versions). So these three should be expected to do about as well as average ones, and 76% for one reply is **below** the 80% mark.
- Short replies were a trap: cut to 1,000 characters, nearly all looked like Argon. The reader now also learns from shortened copies, and three such replies give 84% instead of 56%. That choice was made on this same data.

## Collection

- The Gemini app or site, where the menu shows **both** Argon and Carbon by name. If it does not show both, the study is not run.
- A person asks and copies by hand. No tools, files, saved instructions or memory where these can be turned off. The same thinking setting for all chats, written down.
- Each question in its own new chat, twice per version: 3 questions x 2 versions x 2 rounds = **12 replies**.
- The whole answer is kept. An error, a refusal, or an answer under 300 characters does not count and may be replaced once. A reply is never replaced for any other reason.
- Raw replies stay in the ignored `data` folder.

## Scoring

Once, with `twin1201.py` as committed with this plan. Each reply alone, then the three replies of each version and round together (four groups).

| Result on the 12 single replies | Meaning |
|---|---|
| 10 or more right, and at least 4 of 6 for each version | **Pass** (the plan's mark is 80%) |
| 7 or fewer right | **Drop** the idea (the plan's mark is under 65%) |
| Anything else | Unclear: keep the short list as the answer |

With fewer than 12 replies that count, the result is "not completed". The four groups are reported but do not decide.

**Limits known now.** Twelve replies is a small test: pure guessing would reach 10 of 12 about 2 times in 100. A pass covers this pair, this app and this setting only. The labels rest on the name the app shows.

## Outcome so far: not run (26 December 2026)

No app reply was collected, so nothing was scored. The rules above are unchanged.

- **Gemini website, free account:** the menu lists Auto, Helium, Neon and Carbon. All but Auto are locked, and Argon is not listed. Auto does not say which version answers, so its replies cannot be labelled.
- **Antigravity:** the part of the menu seen lists Helium and Hydrogen. It is a coding tool, not the Gemini app or site this plan requires.

The questions are still unused. Anyone whose Gemini menu offers both Argon and Carbon can run the plan as written.
