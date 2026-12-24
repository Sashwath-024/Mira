# Study 982: more replies help a little, examples from the same app help a lot

Practice results on free lists, live 979 rules. Not a locked test. Code: `mira/ask/more982.py`, `mira/ask/few982.py`.

**How many replies to paste.** Share with the right version or short list, lists grouped by route:

| Replies | Setting seen in training | Hidden route | Kimi, seen | Kimi, hidden |
|---|---|---|---|---|
| 1 | 78 | 62 | 32 | 10 |
| 3 | 93 | 71 | 46 | 10 |
| 5 | 96 | 75 | 57 | 26 |
| 8 | 97 | 76 | 67 | 25 |

Wrong names do not rise for listed models. With five replies, other companies' models get a wrong company more often (7% to 8%, 5% with three). The page now takes up to five.

**How many examples repair a hidden route.** 56 model and route pairs with enough lists, three replies, right version or short list:

| Examples from the new route | Added plainly | Weighted to a third of the model's lists |
|---|---|---|
| 0 | 86 | 86 |
| 1 | 87 | 57 |
| 2 | 87 | 70 |
| 4 | 88 | 86 |
| 8 | 92 | 93 |

Claude gains most: 73 with none, 84 with four weighted, 92 with eight. Fewer than four examples must never be weighted up. Kimi stays at 22 even with eight, because its lists vary so much from one reply to the next.

**Meaning.** In settings MIRA knows, the job is nearly done. What fails is a new setting. The cure is eight lists per model from the real app, with four as the minimum.
