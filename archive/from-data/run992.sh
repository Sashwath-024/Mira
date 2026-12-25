export PYTHONPATH=data/atlas-gpu PYTHONWARNINGS=ignore HF_HUB_OFFLINE=1
until grep -q "^done" data/encoder992.log; do sleep 20; if grep -q "Traceback" data/encoder992.log; then echo encoder failed; tail -5 data/encoder992.log; exit 1; fi; done
date; .venv/Scripts/python.exe -m mira.unified.score992 > data/score992.log 2>&1; echo exit $?; date; grep -E "^(991 mix|992|both|all three|991 (choice|network)|BAR|test|cuts|[A-Za-z]*Error)|^   " data/score992.log | tail -120
