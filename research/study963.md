# 963 • second publisher for transfer and training

Locked 23 December 2026, after reading model names and counts and before any scoring. Local computation, $0.

**Source.** [BullshitBench](https://github.com/petergpt/bullshit-benchmark), MIT, revision ba6807088f70af5dd8db6596aec3a42797ee905b. One-shot answers to software, finance, legal, medical and physics questions built on a false premise. V2 has 100 questions and V1 has 55, most models at two reasoning settings. Files are verified by the SHA-256 in their names. The release gives the requested model ID and a stop reason but no returned model ID, so labels are weaker than SpeechMap labels. Same masks as 962. Texts stay local.

**Exclusions.** Pro variants, stealth and preview aliases without an identified release, and Qwen3.8 Max without the 0902 date are dropped from both sides.

**Test A, new publisher.** Score the frozen 962 systems and 954 and 960 on all V2 questions. Nothing here may be used to change 962. This is the main estimate of transfer to an unseen publisher.

**Test B, more publishers in training.** Hash V2 questions into 50 training, 15 calibration and 35 test questions. Train on those 50 plus V1 questions, together with everything in 962. Then compare with 962 on the 35 held questions, on every independent source listed in 962 and on [Yale physics answers](https://huggingface.co/datasets/yale-nlp/physics-verified-model-outputs) (MIT), which never enter training. Improvement on the 35 questions alone is not evidence of transfer.

**Unknown models.** The 962 held families and siblings stay out of all training and calibration. Other unlisted releases are training negatives on training questions only.

**Reporting.** Exact version, family and false acceptance at 90% known calibration retention, by reasoning setting. Intervals resample questions. Choose between systems on calibration questions only.
