#!/usr/bin/env bash
# Download the official problem manifest and the public solved/unsolved snapshot.
# Usage: code/fetch_data.sh [DATA_DIR]   (default: data/, which is git-ignored)
set -euo pipefail
DATA="${1:-data}"
mkdir -p "$DATA"
# The numbers in results/ use this commit of the official repository; set OFFICIAL_COMMIT=HEAD for the latest.
OFFICIAL_COMMIT="${OFFICIAL_COMMIT:-a0fd6e6f52d82c93ccc06ab91d81e8fa3678256e}"
if [ ! -d "$DATA/official" ]; then
  git clone --depth 1 https://github.com/SAIRcompetition/Andrews-Curtis.git "$DATA/official"
fi
if [ "$OFFICIAL_COMMIT" = HEAD ]; then
  git -C "$DATA/official" fetch -q --depth 1 origin HEAD          # the remote's default branch
  git -C "$DATA/official" checkout -q FETCH_HEAD
else
  git -C "$DATA/official" fetch -q --depth 1 origin "$OFFICIAL_COMMIT"
  git -C "$DATA/official" checkout -q "$OFFICIAL_COMMIT"
fi
git -C "$DATA/official" rev-parse HEAD > "$DATA/official_commit.txt"
curl -fsS "https://api.sair.foundation/api/acc/discoveries/snapshot?problem=ac" -o "$DATA/snap_ac.json"
curl -fsS "https://api.sair.foundation/api/acc/discoveries/snapshot?problem=stable_ac" -o "$DATA/snap_sac.json"
echo "official repo commit: $(cat "$DATA/official_commit.txt")"
python3 -I -c "import json,sys; d=json.load(open(sys.argv[1]))['data']; print('snapshot generatedAt:', d['generatedAt'])" "$DATA/snap_ac.json"
