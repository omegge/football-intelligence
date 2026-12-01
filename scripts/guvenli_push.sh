#!/usr/bin/env bash
# Güvenli normal push (CLAUDE.md sürekli yetki): testler ÇIKIŞ KODUYLA, uzak dal atalığı, gizli bilgi taraması.
# Herhangi bir adım başarısızsa push YAPILMAZ. Force-push ve başka dal yok.
set -euo pipefail
DAL="claude/football-intelligence-daily-ol6r95"
cd "$(git rev-parse --show-toplevel)"
[ "$(git rev-parse --abbrev-ref HEAD)" = "$DAL" ] || { echo "DUR: dal $DAL değil"; exit 2; }
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "DUR: commit'lenmemiş değişiklik var"; exit 2; }
if ! PYTHONPATH=lib:. python3 -m pytest -q -p no:cacheprovider > /tmp/guvenli_push_pytest.txt 2>&1; then
  tail -5 /tmp/guvenli_push_pytest.txt; echo "DUR: testler başarısız (çıkış kodu ≠ 0) — push yapılmadı"; exit 1
fi
tail -1 /tmp/guvenli_push_pytest.txt
git fetch -q origin "$DAL"
git merge-base --is-ancestor FETCH_HEAD HEAD || { echo "DUR: uzak dal yerelin atası değil"; exit 3; }
if git diff FETCH_HEAD HEAD | grep -qiE "x-auth-token:|api[_-]?key *[:=] *['\"][A-Za-z0-9]{16,}|password *[:=]|bearer [A-Za-z0-9]{20,}|fotmob_ligleri"; then
  echo "DUR: gizli bilgi/izinsiz veri şüphesi"; exit 4
fi
git push -q origin "$DAL"
echo "push: $(git rev-parse --short FETCH_HEAD) → $(git rev-parse --short HEAD)"
