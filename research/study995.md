# 995 • text without typing marks

Written 24 December 2026, before any 995 model was fitted. Local computation, $0.

**What was found.** Counts over the 991 training rows show that Claude replies almost never contain a curly apostrophe (at most 1% in any source), while GPT replies usually do (55% to 90% in most sources). In the film answers copied from real apps it is the other way round: 97% of Claude answers have curly apostrophes and 13% of ChatGPT answers do. Web pages change these marks after the model has written them. So 991 may be reading the page, not the writer. `data/diag995` holds the scripts, and the report gives their counts.

**Idea.** Bring every text to one form before MIRA reads it, in training and in use. Four forms are compared:

| Form | What is made equal |
|---|---|
| raw | nothing |
| quotes | curly and straight quotes, special spaces, ellipsis, special hyphens |
| marks | quotes, and Markdown removed as in 993 |
| flat | marks, and every run of spaces and line breaks becomes one space |

**Choice.** One company network of the usual kind per form, on the same rows: the 991 encoder's training rows and the 994 training chats. Judged on sources that no row comes from: the three held pool sources, the essay set without shared groups, held `pyrod3v`, held `gridexis` and the public coding sets `lhtb cal`, `tau` and `android`. Each set is read three times: as it is, with all quotes curly and with all quotes straight. The score is recall averaged over companies, then sources, taking the worst of the three readings per source. The best form is used for the version network, the company network and the encoder. If `raw` wins, the study stops.

**The film answers** raised the idea, so they cannot confirm it. They take no part in the choice and are scored again only after it is committed, marked as exposed.

**Fit after the choice.** The 994 encoder, or 993 if 994 fails its conditions, continues for one epoch on the chosen form, with the 994 company weights. The networks are refitted on the same rows.

**Final.** The LinkedIn drafts of study 994, if still sealed, with the conditions there. They came through the makers' own services, so they test a new publisher and not an app.
