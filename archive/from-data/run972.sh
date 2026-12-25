set -euo pipefail
export PYTHONPATH=data/atlas-gpu PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1; P=.venv/Scripts/python.exe
date +%T; $P -m mira.unified.encoder972 A B > data/encoder972.log 2>&1; date +%T
$P -m mira.unified.score972 --choose > data/choose972.log 2>&1; grep -E "^(network|encoder|average|   )" data/choose972.log; date +%T
git add mira reports research tests; git commit -qm "Record the study 972 company choice"
$P -m mira.unified.encoder972 full > data/encoder972full.log 2>&1; date +%T
$P -m mira.unified.score972 > data/tiers972.log 2>&1; grep -E "^(cuts|cal|test|   9)" data/tiers972.log; date +%T
