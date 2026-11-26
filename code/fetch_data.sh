#!/usr/bin/env bash
# Download the official problem manifest and the public solved/unsolved snapshot.
# Usage: code/fetch_data.sh [DATA_DIR]   (default: data/, which is git-ignored)
set -euo pipefail
DATA="${1:-data}"
mkdir -p "$DATA"
if [ ! -d "$DATA/official" ]; then
  git clone --depth 1 https://github.com/SAIRcompetition/Andrews-Curtis.git "$DATA/official"
fi
git -C "$DATA/official" rev-parse HEAD > "$DATA/official_commit.txt"
curl -fsS "https://api.sair.foundation/api/acc/discoveries/snapshot?problem=ac" -o "$DATA/snap_ac.json"
curl -fsS "https://api.sair.foundation/api/acc/discoveries/snapshot?problem=stable_ac" -o "$DATA/snap_sac.json"
echo "official repo commit: $(cat "$DATA/official_commit.txt")"
python3 -I -c "import json,sys; d=json.load(open(sys.argv[1]))['data']; print('snapshot generatedAt:', d['generatedAt'])" "$DATA/snap_ac.json"
