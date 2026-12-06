#!/usr/bin/env bash
# 장부 → events.json 갱신 → 커밋/푸시 (GitHub Pages 자동 배포)
# 사용:  ./tools/refresh.sh [장부경로]      기본 ../경품응모_장부.csv
set -euo pipefail

cd "$(dirname "$0")/.."
LEDGER="${1:-../경품응모_장부.csv}"
NAME="장바구니털이범"
EMAIL="yougyeom0-blip@users.noreply.github.com"

python3 tools/build_events.py --ledger "$LEDGER" --out events.json

if git diff --quiet -- events.json; then
  echo "변경 없음 — 푸시하지 않습니다."
  exit 0
fi

git add events.json
git -c user.name="$NAME" -c user.email="$EMAIL" commit -q -m "data: $(date '+%Y-%m-%d %H:%M') 목록 갱신"
git push -q origin main
echo "푸시 완료 — 1~2분 뒤 https://yougyeom0-blip.github.io/giveaway-radar/ 에 반영됩니다."
