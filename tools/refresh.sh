#!/usr/bin/env bash
# 외부 경품 사이트 수집 → events.json → 커밋/푸시 (GitHub Pages 자동 배포)
# 사용:  ./tools/refresh.sh            # events.json 만 갱신 (장부 대조 없이)
#        ./tools/refresh.sh --ledger   # 워크스페이스 장부와 대조해 applied.json 도 갱신
set -euo pipefail

cd "$(dirname "$0")/.."
NAME="장바구니털이범"
EMAIL="yougyeom0-blip@users.noreply.github.com"

if [[ "${1:-}" == "--ledger" ]]; then
  # 이벤트하우스 로그인 비밀번호는 vault 의 명명된 비밀값(EVENTHOUSE_PASSWORD)에서 온다.
  # 저장소에는 값이 없고, 실행할 때만 환경변수로 넘어간다.
  EVENTHOUSE_PASSWORD="$EVENTHOUSE_PASSWORD" python3 tools/fetch_external.py      # events.json · applied.json · my_entries.json
else
  EVENTHOUSE_PASSWORD="$EVENTHOUSE_PASSWORD" python3 tools/fetch_external.py --no-ledger
fi

CHANGED=0
for f in events.json applied.json my_entries.json tools/cache/moapick_platform.json tools/cache/eventhouse_pages.json; do
  [[ -f "$f" ]] && ! git diff --quiet -- "$f" && CHANGED=1
done

if [[ "$CHANGED" == "0" ]]; then
  echo "변경 없음 — 푸시하지 않습니다."
  exit 0
fi

git add events.json tools/cache 2>/dev/null || true
[[ -f applied.json ]] && git add applied.json
[[ -f my_entries.json ]] && git add my_entries.json

git -c user.name="$NAME" -c user.email="$EMAIL" commit -q -m "data: $(date '+%Y-%m-%d %H:%M') 자동 수집"
git push -q origin main
echo "푸시 완료 — 1~2분 뒤 https://yougyeom0-blip.github.io/giveaway-radar/ 에 반영됩니다."
