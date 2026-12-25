set -euo pipefail
cd <MIRA>; export PYTHONPATH=data/atlas-gpu PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1
until tail -1 data/encoder991.log | grep -q '^done'; do
  grep -q Traceback data/encoder991.log && { echo "encoder failed"; tail -5 data/encoder991.log; exit 1; }
  sleep 15
done
date +%T; .venv/Scripts/python.exe -u -m mira.unified.net991 > data/net991.log 2>&1 || { tail -5 data/net991.log; exit 1; }
date +%T; .venv/Scripts/python.exe -u -m mira.unified.score991 > data/score991.log 2>&1 || { tail -8 data/score991.log; exit 1; }
date +%T; grep -vE "Loading|UNEXP|^$" data/score991.log | cut -c1-420
