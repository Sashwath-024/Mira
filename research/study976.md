# Study 976: the same Ask mode on more unused lists

Written before scoring. Nothing in 975 changes. The aim is to fill two gaps in its test: companies MIRA has never met, and DeepSeek.

- Unmet companies: ERNIE (two models) and WeLM lists contributed to Dubias but not merged. MIRA has no lists from either company. Step 5 comes through another route.
- DeepSeek V4.1 Flash through the official API with thinking on, plus Grok 4.6 and 4.7, from the Chanshui project (MIT). The Grok captures name their model only by address.
- GPT at xhigh and max thinking from the Dubias holdout archive.

Only accepted replies count. `mira/ask/extra976.py` loads and scores them once, 974 and 975 side by side.

Left out on purpose:

- `modeltrace-bank` holds Kimi K2.6 and K3 lists, but its licence bars Claude and Anthropic and binds anything built from it. Only its description, metadata and accuracy table were read. Its lists were not used.
- `modeltrace-pro` has 60 models, but its rows are stamped a third of a millisecond apart, which real replies cannot be. Treated as made up.
- A GPT-6.3 Astra evidence repository has no licence.
