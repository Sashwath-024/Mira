# MIRA status • 2 January 2027

**New here? Read [START-HERE.md](START-HERE.md).**

[Study 1210](research/study1210.md), Ask mode on Qwen4 Max, Qwen3.8 Max and DeepSeek V4.1 Flash 1214, all on High: rules are locked, no chats yet.

[Study 1209](reports/study1209.md), a fair test of Ask mode on Claude Opus 5, Opus 5.5, Sonnet 5 and Sonnet 5.5 in the Claude app: **mixed**. Three replies together gave Opus 5.5 and Sonnet 5.5 exactly; Opus 5 and Sonnet 5 came out as unknown; none was wrong. Alone, only 2 of 12 were right, and one extra Opus 5.6 reply was called Sonnet 5.6. **The "good enough to rely on" mark is no longer met:** 27 of 47 single replies right (57%, two thirds needed).

[Study 1208](research/study1208.md), the same teaching test for Qwen4 35B with thinking on only: rules and a free Kaggle script are ready, nothing collected yet.

[Study 1207](reports/study1207.md), teaching Ask mode the open Qwen4 35B in many settings: **not completed**, nothing scored or taught. The free Kaggle run worked, but with thinking off Qwen ran far past 300 numbers, so only 6 of 12 test groups are complete and 9 were needed. With thinking on, all 42 replies count. Study 1208 continues with thinking on only. Its Apache 2.0 licence allows learning from it, unlike the Qwen app's terms. It covers Qwen4 35B only, not the Max models.

[Study 1206](research/study1206.md), Ask mode on Claude Fable 5.2 in the normal Claude app: rules are locked, no chats yet. **Paused on 31 December 2026:** nobody we know has Fable 5.2. Gemini 4 Neon is paused for the same reason, with no rules written yet. To continue, it needs a person who has Fable 5.2. The message to send them is in the plan.

[Study 1205](research/study1205.md), Ask mode on Claude Fable 5.2 in Claude Code: rules are locked, not run. The service refused all three requests because the model needs paid credits, as in study 986.

[Study 1204](reports/study1204.md) adds up the real-chat tests. Study 981's "good enough to rely on" mark was met as written on 28 December (no longer, see 1209): 24 of 33 single replies right (73%, two thirds needed), 0 wrong names, 11 models. It depends on counting ChatGPT's Work mode; without it, 15 of 24 (63%) is not enough. GPT, Claude and Gemini do well, Kimi and Qwen do not.

[Study 1203](reports/study1203.md), a small fair test of Ask mode on GPT-6.2 Sol and GPT-6.2 Astra in ChatGPT (Work mode): passed. Both exact from three replies together, and all six replies exact alone. GPT-6.1 Sol, reported separately, got its shared name each time. One account and one setting only.

[Study 1202](reports/study1202.md), a small fair test of Ask mode on Gemini Hydrogen inside Antigravity: passed. Three replies together gave the exact version; alone, two were exact and one was a right short list. One model and one group only.

[Study 1201](research/study1201.md), three ordinary questions to split Gemini 4 Argon from Carbon: questions, scoring and pass marks are locked, not run, because the free Gemini site does not offer both versions by name. In practice on public data one reply is right 76% of the time and three replies 90%.

[Study 1200](reports/study1200.md), a fair test of Ask mode on Qwen4-Max and Qwen3.8-Max in the Qwen app: not completed. Four of six replies ran far past 300 numbers. The two that count came out as unknown, and none got a wrong name.

Ask mode now warns when a reply has more than 400 numbers, on the page file and in `decide978.py`. The question asks for 300, and the limit is a round third above that, chosen without using the replies of study 1106. Answers and scores are unchanged. The published page needs the owner to update it.

[Study 1106](reports/study1106.md), the first fair test of Ask mode in real chats: five of six models exact from three replies, none wrong, Kimi K3.1 Pro unknown. The mark was five. Gemini 4 Argon and Carbon, GPT-6.3 Astra and Qwen are not tested yet.

[How MIRA can reach its goal](research/goal1106.md). Exact versions from ordinary replies should be dropped: trained in one place and read in another, they come out near chance, however many replies are averaged ([1103 to 1105](reports/study1103.md)). Asking works: three number replies split most near-twin versions, and a few fixed ordinary questions split Gemini 4 Argon from Carbon better than numbers do. Filters trained on outside models don't carry over to a new place. The path, pass marks, costs and the laptop's next jobs are in the plan. [Plan if 996 misses only one mark](research/study1102.md) and [review of its code](reports/study1102-review.md).

[Teaching Kimi K3.1 Pro](reports/study1100.md) and [the Kimi short list](reports/study1101.md). Six new real-chat lists from Kimi K3.1 Pro on max: four for learning, two for testing. Taught rules put K3.1 Pro on the short list for one test reply and for both together; the live rules named Kimi K3 or SWE-2.1. The first version narrowly failed the harm check. A slightly wider short list inside Kimi passes it. The page now uses it.

[Quote marks and extra Kimi replies](reports/study989.md). Study 989 checked two questions from study 995. Turning all quotes curly drops Claude from 94% to 13% on a new publisher when MIRA was trained on quotes as published. Straight quotes remove that weakness but don't raise the average there. Extra Kimi replies from one place did not make other companies look like Kimi in a consistent way.

[Learning from several places](reports/study988.md). Study 988 searched once for new free replies. It found one learning set for all six companies (mostly older versions) and, unopened, 174 answers from the real ChatGPT, Gemini and DeepSeek websites that could serve as a company-level final test. Training on two small places instead of one gave no clear gain on a third, but every score was close to guessing, so the test was too small to settle it.

[One small language model per company](reports/study987.md). Study 987 tried it for ordinary replies in the cloud. Alone it is no better than the usual classifier on a new publisher. Mixed in, it adds 4 points with formatting marks and about nothing without them. Refitting the usual classifier on fresh questions gives a similar gain for almost no work. Reading more replies does not fix a new place: Kimi, DeepSeek and Qwen are then called Claude more often, not less.

[First fair test of Ask mode](reports/study986.md). Study 986 scored the live rules once on 15 fresh replies from Claude Haiku 5.5, Sonnet 5.6 and Opus 5.6, run as Claude Code helpers. 14 exact, 1 company only, 0 wrong, and all three groups of three exact. Claude only, and not the normal chat app. Fable 5.2 could not be run without paid credits.

[Why MIRA is stuck](research/study984.md). Ask mode is close to solved in settings it has seen and loses most in new ones. Eight example lists from a new route bring three-reply answers there from 86% to 93% ([982](reports/study982.md)). Ordinary text has not given exact versions outside the training sources, for us or in published work. A quiz of obscure facts was checked and not built ([983](reports/study983.md)). The page now takes five replies.

[What to expect in a new app](reports/study980.md). With a whole route hidden from training, three replies gave the right version or short list 76% of the time, unknown 15%, wrong 3%. This is the fairer guide for real chats. Several other methods gave no gain, so new lists from real apps matter most.

[Kimi K3 with thinking on](reports/study979.md). SWE-2.1 was trained on Kimi K3 by its makers, so study 979 counts its lists as Kimi K3 with thinking on and answers "Kimi K3 or SWE-2.1". The real Kimi K3 chat, unknown until now, gets that answer; it also gave the idea, so it is not a test. Nothing else moved. Kimi K3.1 Pro with thinking on is still unknown. On the browser page.

[Ask mode, fourth version](reports/study978.md). Study 978 adds a comparison inside the chosen company to tell look-alike versions apart. In practice runs with three replies the exact version came out in 83% of cases (73% under 977), wrong names 0.8% (0.4%). Gemini rose from 30% to 56%. No locked test yet. Kimi is unchanged.

[Ask mode, third version](reports/study977.md). Study 977 adds 1,302 lists and 318 measurements to the 975 rules and was on the browser page until 978. Cross-validated with three replies, the right version or short list came out in 90% of cases (87% before) and unknown in 5.5%. No locked test yet, because every free list is used. On eight real chats it named Gemini Helium, Claude Opus 5.6 and GPT-6.3 Astra (three replies together). Kimi still comes out as unknown. No app change. Next: Kimi chat lists, then one locked test on new chats.

[Second check of 975](reports/study976.md). Study 976 scored the unchanged 975 rules once on more unused lists. Three replies gave the right version or short list for 32 of 36 GPT groups at high thinking and 16 of 16 DeepSeek groups, none wrong. None of 297 lists from unlisted models got a version name; 11 got a wrong company.

[Ask mode, second version](reports/study975.md). Study 975 added about 1,700 free lists and new answer rules. On reserved GPT and Claude lists scored once, three replies gave the right version or short list for 184 of 187 groups, against 105 for 974, with 1 unknown and none wrong. 180 of 187 without that source in training. Gemini, Kimi, Qwen and DeepSeek had no fresh lists to test. Kimi chats still come out as unknown. The browser page uses the new rules. No app change. Next: Kimi chat lists and a fresh test on real chats.

[Ask mode](reports/study974.md). Study 974 answers with an exact version, a short list, a company or unknown. On 136 three-list groups from listed models, scored once, it gave 100 right answers, 36 unknown and none wrong. Unlisted models were wrongly named in 19 of 263. API replies only. Kimi chats with thinking come out as unknown. A browser page is in `mira/ask/page`. No app change. Next: Kimi chat lists and a fresh test on real chats.

[Asking a fixed question](reports/study973.md). Feasibility check 973 scored lists of about 300 numbers from public API replies. Three lists gave the exact version for 613 of 681 groups and the company for 680, with GPT-6 Astra and GPT-6.1 Sol joined. Unlisted models were wrongly named in 3%. Chat apps are untested. No app change. Next: a few lists from real chat apps.

[Typing marks](reports/study995.md). Study 995 straightened quote marks in training and use. MIRA no longer changes its answer with them (worst reading 43.8% to 53.1%), but text as it is lost 2.6 points and outsiders got 25% more wrong names, so it is not adopted and the LinkedIn final stays sealed. On the exposed film answers Claude goes from 21 to 243 of 270, while ChatGPT and Gemini get worse and lean to Kimi. [Study 996](research/study996.md) uses straight quotes as the one planned change from 991. Its training is finished and its comparison is paused at 49 of 54 sets, with the laptop off. The plan says how to resume.

[Everyday chats](reports/study994.md). Study 994 trained on open Kimi, Qwen, DeepSeek and Claude chats. It learned those collections (Qwen 180 to 802 of 852 on other questions) but not Kimi from a new publisher (82 to 60 of 736), so it is not adopted. **Main cause of the app failure found:** quote marks. Training Claude replies almost never have curly apostrophes and GPT replies usually do, while the Claude app adds them. Changing only the quote marks in 270 Claude app answers took the 991 encoder from 17 to 266 right companies. Next: [study 995](research/study995.md) trains without typing marks. No app change.

[Formatting marks and ordinary chats](reports/study993.md). Study 993 trained with and without bold marks, headings and bullets. Best guesses improved, but it narrowly missed its bar and named more outsiders, so 991 stays the candidate. A first look at open chats found the bigger gap: 991 has the right company for 11% to 27% of Kimi K3, 21% of Qwen 3.8 Max and 8% of DeepSeek V4.1 Flash chat answers. No app change. Next: study 994 trains on ordinary chats.

[Larger reader and real apps](reports/study992.md). Study 992 trained a larger reader. It gained about 2 points and gave more outsiders a wrong name, so it is not adopted. On answers from the real ChatGPT, Claude, Gemini and DeepSeek apps, scored once, 991 had the right company for 322 of 1,078 and called most Claude answers GPT. Missing formatting marks explain only a small part: removing them from SpeechMap costs 5 points on the version and 2 on the company. No app change.

[Everyday paragraphs](reports/study991.md). Study 991 trained on 42,703 open short passages. On another publisher's essays scored once, the best guess had the right company for 767 of 1,704 listed replies, against 439 for 970, and the right version for 502 against 64. Kimi is still found only 55 times in 457, and more outsiders get a wrong company name on older tests. 991 is the research candidate for everyday text. No app change. Next: a larger reader.

[Writer or coding app](reports/study990.md). Study 990 compared 15 ways to stop the company network learning the coding app. None gained more than 0.8 points on held-out sources, so its final test was cancelled unopened. 970 stays the candidate. Next: everyday paragraphs from an open pool.

[Kimi, Qwen and DeepSeek](reports/study972.md). Study 972 added a company encoder and did not help. On two publishers scored once, the company guess was right for 111 of 734 replies from these three, against 114 for 970, with more wrong company answers. 970 stays the research candidate. No app change. Next: training sources where several companies share one harness.

[Several replies](reports/study971.md). Study 971 read 1, 2, 4 and 8 messages of one coding session together, with nothing trained. The version gained 4 to 11 points and stayed at 17% to 37%. With eight messages the company was right for every GPT, Claude and Gemini session, and almost never for Kimi, Qwen and DeepSeek. No app change. Next: repair the company answer for those three.

[More coding](reports/study970.md). Study 970 added 6,431 coding replies. On a robot-control coding benchmark scored once, the version was right for 207 of 1,322 before filtering, no better than 969 and below a constant guess of 366. Wrong versions given fell from 404 to 204 and right company-only answers rose from 271 to 443. No app change. Next: several messages from one session read together.

[Three answers](reports/study969.md). Study 969 answers with a version, a company or unknown. On a coding benchmark scored once, wrong versions fell from 505 to 247 of 1,587 and right versions from 389 to 291, with 274 right company-only answers. The version classifier gets only 30% there before filtering. No app change. Next: more coding by GPT-6 Luna, Kimi and DeepSeek, and a new final source.

[Many more makers](reports/study968.md). Study 968 did not improve the filter at its locked cut. On nine fresh makers it names 965 of 2,621, against 715 for the 967 rule. It keeps more correct answers. The 966 classifier with the 967 filter stays the candidate. No app change. Next: unlisted coding replies, and a company-only answer when the version is doubtful.

[New filter](reports/study967.md). Study 967 keeps the 966 classifier and brings false names on older AgentLogs models down from 727 to 148 of 1,440. On ten fresh releases it still names 854 of 2,829. No app change.

[Balanced agent benchmarks](reports/study966.md). Study 966 reached 33/60 exact and 58/60 family on a publisher scored once, against 26/60 for 965. AgentLogs rose to 18/33, above 954 and 960. The filter got worse, with 727/1,440 older models accepted there. No app change. Next: a new filter, then coding replies for GPT-6.3 Astra, Kimi K3 and Fable 5.1.

[Coding replies from many publishers](reports/study965.md). Study 965 added 3,627 open coding replies. Team coding rose to 894/1,196 and older coding models on AgentLogs are wrongly named 104 instead of 845 times in 1,440. Final publishers scored 81/141, against 79 for 954 and 77 for always answering Opus 5.5. SpeechMap fell to 7,361/9,799 and AgentLogs stays at 3/33. No app change. Next need: balanced GPT, Kimi, Qwen and DeepSeek coding replies.

[32-model study](reports/study964.md). Studies 962–964 cover GPT-6 Astra onward, Claude Opus 5 onward, Gemini 4 Argon onward and three releases each from Kimi, Qwen and DeepSeek. New questions from trained publishers: 7,787/9,799 and 969/1,492 exact. A new rejection rule cut false names on eight unseen releases from 1,160 to 239 of 2,409. It fails on unfamiliar coding and physics replies. No app change. Next need: licensed real-work replies from more publishers.

[Agent handoff](HANDOFF.md) · [Latest training and rejection results](reports/training960.md). Studies 959–961 trained on 13,000 controlled replies across 20 versions and 3,900 older controls. The primary combination scored 2,216/4,000 on new SpeechMap prompts and 14/200 on the earlier all-version forms. The last veto rejected only 11/800 new outsiders. No app change.

[Fresh reply tests](reports/transfer958.md) completed AgentLogs and added 74 target replies across eight versions plus 1,440 older controls. Improved Claude identification and rejection on AgentLogs did not transfer consistently. No exact hits on the new GPT or Gemini samples. [Earlier all-version forms](reports/conditional954.md) remain at 14/200. Keep installed choices unchanged.

## Expanded single-reply mode

[Open Neural Lab](Start%20MIRA%20Neural%20Lab.cmd) and select **Expanded (949)** for the experimental comparison. [Controlled transfer](reports/team949.md) improved from 211 to 568 correct among 1,386 held coding turns. Only 14/200 all-version forms were correct. [Real project audit](reports/projects950.md) found more known replies retained but 144/500 older answers accepted versus 45/500. Session-only labels remain separate. Keep the original selected by default.

## Neural Lab

[Offline research launcher](Start%20MIRA%20Neural%20Lab.cmd) · [Results](reports/neural944.md) · [Reproduction](docs/neural944.md)

3,064 distinct work and outsider reply prefixes across 54 contributing repositories. The neural model got 70/106 known replies right on one developer's projects and 11/200 on all-version forms. A separate screen reduced older-version false accepts but retained only 240/478 known replies from other publishers. GPT and Gemini remain major gaps. No new verified consumer-chat coverage. Keep the original default.

## Single-reply reference comparison

[Seven matched questions](reports/verification942.md) gave 27/63 versus 9/63 on nine versions across apps. [Another publisher](reports/transfer943.md) erased the advantage at 2/11 for all three restricted methods. Unknown rejection failed. Keep the existing default. No new verified consumer-chat versions.

## Cross-setting replay

[Weekly and unrelated-task results](reports/work940.md) show perfect separation of three configured agents within one environment. On two unrelated tasks, the mixture got 3/14 eligible replies right versus 2/14 for the original app. Both accepted 3/9 outsiders. No change to the default or independently verified chat coverage.

## Publisher transfer and comparable tasks

[Results and coverage](reports/work937.md) include nine developer replies linked to GPT-6.2 Sol by client context. The new pair adjustment got 246/308 on a two-release refit holdout and 46/54 on the exposed Pi sample, below constant Fable there. It missed all 14 eligible target replies on two new controlled tasks and accepted more outsiders. Keep the original lab.

## Public research sessions

[Research sessions and focused training](reports/work935.md) added 927 eligible research replies and an independent Fable training source. The exposed 54-reply check rose from 1 to 4 correct. One of 32 retained replies was right. Older-version false accepts depended heavily on the confidence score. Ten of twenty labels have some real-work coverage. No default change.

## Real coding session check

[Version results](reports/visible.md) include 83 additional enrolled and 678 older-version replies. Both classifiers got 1/54 right in sessions without previously scored replies. No change to the default. [Storage and recovery](docs/storage.md) lists the pinned generators retired from the local cache.

## Single-response transfer

[Development report](reports/transfer.md) covers 23 real coding replies across six logged versions and 500 additional staged training answers. The new model scored 17/200 on forms and 6/23 on coding replies. Session weighting reversed the apparent coding gain. Both new rejection approaches accepted more outsiders. Keep the existing lab unchanged. Fourteen versions still lack eligible real-work replies in this study.

## Unified Lab

[Results and application](reports/unified.md) include one forced 20-setting classifier and a separate family screen. The latter retained 483/731 historical known replies with 460 correct. Grok is now an enrolled negative. Rejection remains unreliable on new providers. Exact classification scored 5/200 across all 20 form labels. No release recommendation.

## Frontier Lab

[Results and local launcher](reports/current.md) cover 20 reported text-model labels and two separate forced panels spanning nine releases. The four-way ensemble got 63/96 on complete science blocks, 101/184 across all attempts. Conservative family decisions retained 157/731 historical chats and falsely accepted 131/600 Grok answers. No unrestricted identification or release recommendation. All prior labs remain separate.

## Shared conversation research

[Conversation Lab](reports/fresh.md) is a separate local experiment. The corrected model scored 84.6% macro recall on shared chats, 81.7% after reformatting and 40.2% on tutoring. It accepted 456 of 600 Grok replies. Keep the earlier apps and sealed tests intact. No verified version detection or deployment recommendation.

## Cross-publisher study

[Diversity Lab](docs/diverse.md) is a private, noncommercial comparison. The [study](reports/diverse.md) raised the five-choice Mer score from 61 to 147 of 465. Word evidence alone scored 205. Group-balanced tutoring accuracy rose 7.74 points. Unfamiliar-source acceptance, earlier-domain regression and short-answer failures prevent promotion. The previous labs remain intact.

## Neural family study

[ATLAS-inspired network](reports/atlas.md) trained locally on 5,000 designated MAABench training examples. New-domain fusion 78.93% versus 76.27% character. The advancement gate failed. The five-family classifier got only 61/465 right on another publisher's GPT and Claude replies. Keep the [noncommercial lab](docs/atlas.md) isolated. Do not promote or replace existing applications.

## External comparison

[MAABench](reports/maa.md) supplied 51,315 private noncommercial evaluation examples. The pooled character model scored 62.51% on balanced GPT versus Claude under joint shift. It accepted most unfamiliar responses. No app changes or training on MAABench.

## One reply

The [single-answer study](reports/single.md) trained on 14,300 public benchmark answers. The combination got 49.5% of individual new-domain answers right against four historical groups. Unknown detection failed. [Local preview](docs/single.md) only. The 12 earlier studies remain intact. No live hosted model enrollment.

## Pilot 12

[Local study](reports/pilot12.md) completed 4,896 calls. The two-reply gain was uncertain and four completion checks failed. Neither change advances. No live hosted access or spending. [MIRA 12](docs/pilot12.md) is an optional manual comparison, isolated from the local checkpoint preview.

## Previous study • Pilot 11

[Published response trials](reports/pilot11.md) on 44,000 records. Four-reply reported setting accuracy was 98.0% on words and 73.5% on questionnaires. Unfamiliar acceptance was 31/648 and 105/126 respectively. No new deployment verified or enrolled, no training or hosted inference. The [viewer](reports/pilot11.html) is separate from MIRA 10.

## Earlier study • Pilot 10

[Results](reports/pilot10.md) and [desktop guide](docs/pilot10.md). Four ranked questions improved on four shuffled on both days, but the repeat missed Coder1500 protection. Use eight for unfamiliar cases. The separate twelve-way lab includes local gpt-oss-20b and Qwen3.5-4B. It cannot reject unknowns. No hosted frontier snapshots verified, no fees or sealed access.

## Earlier study • Pilot 9

[Pilot 9](reports/pilot9.md) completed. Verifier rejection reduced false accepts from 28 to 4 of 64, driven by Phi. Smol360 coverage missed the minimum. No promotion. Optional Start MIRA 9.cmd adds a second check. The original launcher remains unchanged. 450 public API trial records quarantined, no verified frontier deployment admitted.

## Earlier study • Pilot 8

[Local research preview](docs/pilot8.md) and [study](reports/pilot8.md). Same-question verifier ranked 311/320 known episodes correctly, then 290/320 under a combined shift with 257 known accepts and 39/160 unfamiliar accepts. Completion and rejection failed. No promotion. No hosted generation, service costs, sealed access or unrestricted search.

## Earlier milestone • Pilot 7

[Pilot 7](reports/pilot7.md) completed 9,920 slots and 64 separate repair controls. Two of 70 groups failed completion. Six-question unknown false acceptance fell from 164/168 to 88/168. Known selective accuracy declined and coverage drifted. Neither question challenger passed. Best exploratory exact score 243/560 at eight adaptive questions. No promotion or autonomous optimization. Repeat scoring and independent review agree. Zero service spend and no sealed access.

[Public intake](reports/frontier-pilot7.md) added 485 quarantined records. Zero verified frontier deployments admitted. [Reproduction](docs/pilot7.md) and [next experiment](docs/roadmap.md). Private archive data/MIRA-DB-pilot7-v1-877efade4407.zip.

## Earlier completed milestone • Pilot 6

The [sixth study](reports/pilot6.md) collected 14,000 scheduled slots plus 160 separate framework controls. Ten known deployments including the matched Qwen 7B pair and two previously unseen model lines. Qwen500 recall rose from 24/40 to 29/40, p=.125. Fixed achieved 307/400 overall and challenger 312/400. Danube completed only 376/400. The quality, source regression, statistical and confidence gates failed. The locked policy is rejected for promotion. No search, paid calls, publication or sealed access. Both fits reproduced. Independent review confirmed the decision.

Start with the [tables](reports/pilot6-tables.md), [reproduction guide](docs/pilot6.md) and [next experiment](docs/roadmap.md). The separate [frontier intake](reports/frontier-intake.md) retained 75 attributed high-effort gpt-oss-120b answers from NVIDIA for provenance review. No frontier label admitted. No proprietary inference. Private archive data/MIRA-DB-pilot6-v1-47ca6f0d524c.zip.

## Historical planning review • 16 December

The [phase plan](docs/frontier-plan.md) covers verified frontier data, active and passive identification, robust representation learning, rejection and independent confirmation. [Pilot 6](research/pilot6-protocol.md) was locked at f19793c. At the planning review downloads were partial and no Pilot 6 response collection was present. The plan preserves the protocol. Zero financial expenditure remains authorized.

The [review queue](catalogue/frontier-review-2026-12-16.csv) has 76 historical configuration leads and a separate DeepSeek alias update. All are on hold for admission. The [Pilot 5 scorecard](reports/pilot5-robustness-floor.csv) reports the mean, worst environment and worst individual model-condition recall. These are retrospective comparisons. No frontier-wide accuracy has been demonstrated.

## Historical milestone • Pilot 5

The [remediation screen](reports/pilot5-remediation.md) and fresh completion checks passed. Eight known deployments, a separate 7B sibling and a held-family rejection study. The primary unseen-instruction comparison at eight responses favored neutral repeats 157/192 over instruction augmentation 150/192. Augmentation helped on the specific terse instruction seen in training. The augmented classifier missed Qwen500 in all 24 unseen episodes. Unknown family false acceptance was 19/48. Do not promote any model or threshold to deployment.

The five-weight search completed 25 comparisons with no qualifying improvement. No additional search authorized by these results. The sealed test remains untouched. Zero service spending. Both fits and unknown replays matched. Read the [study](reports/pilot5.md), [tables](reports/pilot5-tables.md), [reproduction guide](docs/pilot5.md), [research assessment](research/pilot5-literature.md) and [roadmap](docs/roadmap.md). Private archive data/MIRA-DB-pilot5-v1-a371f932be56.zip.

## Historical milestone • Pilot 4 complete

Eight verified deployments, 16 held panels, 128 development episodes, 5,440 scheduled answers, 5,650 attempts. At 32 slots fusion reached 109/128 and the ensemble 111/128. At eight slots candidate-specific selection trailed fixed 80 to 84. Both prespecified Holm p-values were .906. Nine of 19 fusion errors confused Qwen500 and Coder1500. The system instruction shift sharply reduced accuracy. LFM350 native and seven plain strata failed the completion gate. Keep search disabled, the final test sealed and all raw artifacts private. Zero spend. No novelty claim.

Read the [study](reports/pilot4.md), [measurement tables](reports/pilot4-tables.md), [curves](reports/pilot4-curves.svg), [methods and reproduction](docs/pilot4.md), [prior art](research/pilot4-literature.md) and [next steps](docs/roadmap.md). Archive data/MIRA-DB-pilot4-v1-e00b2999a157.zip. The two fits matched on 26 artifacts and an independent review checked primary results. Codex assisted with research, software and reporting.

## Historical milestone • pilot 3 complete

Five pinned deployments, 10 development panels, 800 answers, 400 complete pairs, 50 same-model episodes. All calls ended at EOS. No replacements, no costs, no cloud job, no sealed data. The combined classifier reached 41/50 after sixteen calls. Eight of nine errors were Qwen sibling swaps. Explicit transitions scored 35/50 versus ordered behaviour 37/50. Adaptive selection at eight calls scored 35/50 versus fixed 31/50. Both Holm-adjusted p-values exceeded .60. An exploratory formatting control reached 43/50. No superiority, semantic fingerprint, novelty or publication claim.

Read the [statistical report](reports/pilot3.md), [length reassessment](reports/pilot3-reassessment.md), [curves](reports/pilot3-curves.svg), [aggregate metrics](reports/pilot3.json), [protocol](research/pilot3-protocol.md) and [reproduction guide](docs/pilot3.md). The next priority is repeat-controlled, within-family identification and cross-wrapper replication. Keep optimization disabled. Do not extrapolate these closed-set rates to anonymous services.

Private archive data/MIRA-DB-pilot3-v1-f1081d0bb1a5.zip, SHA-256 d3a22f2bbb6dcad93c4f300a72f67b27b8e5703d0fd0ebc943de6fd6034c11c7. First run pilot3-1797267015831797600, repeat fit pilot3-1797267374776897000. Both produced identical hashes for 33 artifacts including 30 scratch CNN checkpoints and identical logits for 13 methods. This verifies retraining on fixed data only. All 195 replay grids were checked, including independent aggregate review. Codex assisted with tasks, data acquisition, code, statistics and reporting. The student authors must independently check the work and institutional rules before submission.

## Historical milestone • pilot 2 complete

**Hold expansion and optimization.** Five local deployments across three families, 640 planned cells, 663 attempts, 629 usable individual answers. Only 29/32 tasks were complete across targets, below the prespecified 31. Strict matching kept 26 tasks covering all eight domains. Ordered pairs scored 64/260 and differential features 65/260, p = 1.0. No convincing differential advantage. Formatting remained competitive. No paid requests, remote generation, sealed test use or publication. See [report](reports/pilot2.md), [tables](reports/pilot2-tables.md), [aggregate JSON](reports/pilot2.json) and [reproduction guide](docs/pilot2.md).

Private archive data/pilot2/MIRA-DB-pilot2-v1-991ff89332b1.zip, SHA-256 84459d5fa908f86f16eddd0460e8f344ab9fb51489d8a5a93ed67bab0bddebfd. Run pilot2-1797250353898553800. All 35 tests passed. Verified 100 evaluation artifacts and 45 method/panel prediction grids. Codex assisted with task drafting, license review, GPU collection, implementation, evaluation and reporting. Independent Codex review checked design, controls and measurements. Verify sources and disclosure requirements before external use.

## Historical milestone • smoke v1

**Hold expansion.** The 96-row smoke run is complete. Only 2/12 parent blocks met the prespecified EOS requirement. The length-only diagnostic exceeded each CNN seed. No model is cleared for deployment. See [measurements](reports/smoke-v1.md), [protocol](research/protocol.md) and [next decisions](docs/roadmap.md).

## Scope and evidence

The project accepts verified and legally usable models beyond Arena. Preserved the original Phase 0 commit 3858a3a, 76-row roster, SQL schema, allocation and all eight tests. No anonymous Arena data. Two pinned local SmolLM2 Instruct checkpoints were used under the [private smoke scope](research/access.md). No hosted inference, publication or paid services. Spend ₹0 / $0.

* Tooling audit, [decision log](docs/decisions.md), project instructions, nine validated skills and four parsed role definitions are in Git. Open MIRA as the workspace root for discovery. Project registration in this chat was not demonstrated. Independent reviews used the available subagent service.
* Generated 48 outputs per artifact, audited database, fitted character n-gram and length controls, trained nine small CNNs from random initialization per run and tested ordered, repeat and differential pairs. Four runs reproduced all predictions and weight hashes. These are exploratory pipeline diagnostics only.
* All 29 tests passed in the project environment, with no broken package requirements. Windows sandbox restrictions required a simulated link-count check in the sandbox. The real hard-link test also passed separately in a temporary directory outside the sandbox. The final two fits also compared installed runtime versions.
* Test with the isolated Windows CPU environment. Secrets, weights, raw responses and checkpoints are ignored. No GPU training, cloud job, full optimization, calibrated model, unknown-model benchmark, cross-wrapper replication, application or journal manuscript yet. The adaptive math uses synthetic tests only. Sealed evaluation material has not been collected.
* Next study requires fresh tasks and redesigned controls for truncation and actual token use. Do not tune or scale using the current 96 observations. University D1/D2 eligibility and AI disclosure remain unresolved without the applicable institutional policy.

## Prior decisions and contributions

The separate 25-call cap diagnostic matched all original prefixes. Three responses still lacked EOS by 256 tokens, leaving 9/12 blocks complete in the replay scenario. There are still only 96 primary observations. See [results](reports/smoke-v1.md). The independent security review identified linked artifact writes and missing whole cells. Local staging, redirect checks and the separate frozen-grid validator address these cases. These controls assume a trusted local workspace. No arbitrary upload support exists.

001. Separate listings, routes and verified labels. 002. Compare paired evidence with matched controls. 003. Python and SQLite remain the foundation. 004. Codex assisted with public-source review, experiment design, code, data generation orchestration, testing, analysis and documentation. An independent Codex reviewer checked design and measurements. Student authors must verify claims, licenses and institutional disclosure obligations. Subsequent decisions are logged in docs/decisions.md.

Runtime dependencies and versions are in requirements-win-cpu.txt. Python uses the PSF license and SQLite is public domain. Core packages include PyTorch, NumPy, SciPy and scikit-learn (BSD-family), Transformers and safetensors (Apache-2.0), PyYAML (MIT). Retain package license notices and audit all transitive licenses before redistribution. No third-party research code was imported into the methodology.
