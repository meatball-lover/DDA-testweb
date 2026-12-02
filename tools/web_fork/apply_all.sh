#!/bin/sh
# Regenerate data/raw/keybindings.json from upstream's 0.I file plus every fork change, in order.
# usage: tools/web_fork/apply_all.sh   (from the repo root)
set -e
cd "$(git rev-parse --show-toplevel)"
git show 7b2efa5cea38e4d4d97dd0e63b28b9148623da59:data/raw/keybindings.json > data/raw/keybindings.json
for s in remap house_rules chargen main_game screens; do
  python3 -I "tools/web_fork/$s.py" .
done
python3 -I tools/web_fork/audit.py . --quiet
