#!/usr/bin/env bash
# Selective publish: test copy (menu-test/) -> live (root): only the changes made since the last "Publish" commit.
# (The Projects pages went live on 21 Dec 2026 together with Trucks and Hired In; there is no test-only part now.)
# Run from the repo root.  Default = dry run (applies the patch and runs every check, commits nothing).
#   tools/publish_selective.sh                 dry run
#   tools/publish_selective.sh --push "text"   commit "Publish: text", push, wait for the Pages run
# Run --push ONLY when his message names the action ("publish").
# Stops (exit 1) on the first problem. No fleet data in this file (public repo).
set -u
cd "$(dirname "$0")/.." || exit 1
PUSH=0; MSG=""
if [ "${1:-}" = "--push" ]; then PUSH=1; MSG="${2:-}"; [ -z "$MSG" ] && { echo "STOP: give a message: --push \"text\""; exit 1; }; fi
fail(){ echo "STOP: $*"; git checkout -q index.html appdata.js 2>/dev/null; exit 1; }

[ "$(git rev-parse --abbrev-ref HEAD)" = main ] || fail "not on main"
git pull -q --ff-only || fail "pull failed"
[ -z "$(git status --porcelain)" ] || fail "working tree not clean: $(git status --short | head -3)"

L=$(git log --format=%h --grep='^Publish' -1)
[ -n "$L" ] || { git fetch -q --depth=200 2>/dev/null; L=$(git log --format=%h --grep='^Publish' -1); }
[ -n "$L" ] || fail "no earlier 'Publish' commit found"
echo "Last publish commit: $L"

# This script copies only index.html and appdata.js. Every other file of the test copy must already be the same in the root (31 Dec 2026).
for f in menu-test/*.js menu-test/assets/*; do r=${f#menu-test/}; [ "$r" = appdata.js ] && continue
  cmp -s "$f" "$r" || fail "$r is missing or old in the root: copy it from menu-test/, commit (message must not start with Publish), then run again"
done

git diff -U1 "$L" HEAD -- menu-test/index.html menu-test/appdata.js | sed 's#menu-test/##g' > /tmp/pub.patch
if [ ! -s /tmp/pub.patch ]; then echo "Nothing to publish: the test copy has no change since $L."; exit 0; fi
echo "Patch: $(grep -c '^[+-][^+-]' /tmp/pub.patch) changed lines"

git apply --check -C1 /tmp/pub.patch 2>/tmp/pub.err || { cat /tmp/pub.err | head -5; fail "patch does not apply cleanly (files drifted). Apply the rejected hunks by hand, then re-run."; }
git apply -C1 /tmp/pub.patch || fail "apply failed"
rm -f ./*.rej ./*.orig

[ "$(grep -c pgProjects index.html)" -gt 0 ] || fail "pgProjects missing from live index.html (the Projects pages are live since 21 Dec 2026)"
node --check appdata.js || fail "appdata.js does not parse"
python3 - <<'PY' || fail "page script does not parse"
import subprocess,sys
s=open('index.html').read()
i=s.index('id="pagejs"'); j=s.index('</script>',i)
open('/tmp/pagejs.js','w').write(s[s.index('>',i)+1:j])
r=subprocess.run(['node','-e',"new Function(require('fs').readFileSync('/tmp/pagejs.js','utf8'))"])
sys.exit(r.returncode)
PY

pgrep -f "http.server 8123" >/dev/null || { setsid nohup python3 -m http.server 8123 >/dev/null 2>&1 & sleep 1; }
for t in check_page check_pages check_people_docs check_projects check_hired_month check_edit_windows check_gps check_versions check_truckday; do
  out=$(python3 tests/$t.py index.html 2>&1 | tail -1); echo "$t: $out"
  case "$t:$out" in
    check_page:*"errs []"*) ;;
    check_pages:OK*) ;;
    check_people_docs:OK*"errs []"*) ;;
    check_projects:OK*) ;;
    check_hired_month:OK*) ;;
    check_edit_windows:*OK) ;;
    check_gps:*OK) ;;
    check_versions:*OK) ;;
    check_truckday:OK) ;;
    *) fail "$t did not pass" ;;
  esac
done
python3 tests/check_card.py index.html 2>&1 | tail -1 | grep -qi 'error\|traceback' && fail "check_card reported errors"

echo "--- Live now differs from the test copy only here (review: should be nothing, or lines you know about):"
diff index.html menu-test/index.html | grep '^<' | cut -c1-120 | head -10
echo "ALL CHECKS PASSED."
if [ $PUSH = 0 ]; then echo "Dry run done (files changed in the working tree, nothing committed). Undo with: git checkout index.html appdata.js"; exit 0; fi
git add index.html appdata.js && git commit -qm "Publish: $MSG" || fail "commit failed"
git -c push.negotiate=true push origin main || fail "push failed"
sleep 75; gh run list --limit 1
echo "Pushed. Ask him to check with Ctrl+F5. The cloud shell cannot open github.io."
