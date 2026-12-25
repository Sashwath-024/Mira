# Study 983: a quiz of obscure facts cannot be shown to separate the newest versions

[KBF](https://github.com/Ooo0ption/KBF) (Apache 2.0, [paper](https://arxiv.org/abs/2605.29524)) asks obscure facts and uses the reference model's own stable answers as its mark. It reports no false alarms under changed system prompts and temperature, and it works by copy and paste. Its free reference files cover 14 of our 32 versions, among them Kimi K3 and K3.1 Pro.

**Check.** Files list answers only to each model's own questions, so models were compared where they share a question, using KBF's own tolerances.

- A model disagrees with its own earlier answers on 1% to 10%.
- GPT-6 Astra and GPT-6.1 Sol differ on 0 of 98 shared questions, GPT-6.2 Astra and GPT-6.3 Astra on 0 of 113, Kimi K3 and K3.1 Pro on 0 of 30.
- Kimi K3.1 Pro differs from Claude versions on 3% to 12%, Sonnet 5.5 from DeepSeek V4.1 Flash on 6 of 16.

**Limits.** Shared questions are the ones several models know well, so they understate the differences. How a sibling answers the unshared questions is not in the files.

**Decision.** Not built. Showing that it works would need every candidate model to answer the same quiz. It stays an option for checking one named model, such as "is this really Kimi K3.1 Pro?".
