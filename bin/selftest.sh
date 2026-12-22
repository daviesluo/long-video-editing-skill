#!/bin/sh
# Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache
# License 2.0, whose text is the LICENSE file in this package. Keep this
# notice when you copy the script.
#
#   sh bin/selftest.sh
#
# 1. The package: two identical pointers with SKILL.md's own front matter;
#    every reference named and present; every relative link resolves; every
#    tool and command SKILL.md names exists.
# 2. Hygiene: no address, session id, key, model identifier or commit trailer;
#    the owner only in the credit and the repository's URL; none of the strings
#    of a private deny-list (VIDEO_SKILL_DENYLIST=<file> or
#    bin/denylist.local), so that no fork publishes its own series by accident.
# 3. The tools: bin/selftest_tools.py, on inputs with known answers, and the
#    thumbnail drawn in Chrome if there is one.
#
# A step whose tools are missing is reported as skipped, never as passed.
set -u
PYTHONDONTWRITEBYTECODE=1; export PYTHONDONTWRITEBYTECODE
HERE=$(cd "$(dirname "$0")" && pwd); cd "$HERE/.." || exit 1
T=$(mktemp -d) || exit 1; trap 'rm -rf "$T"' EXIT INT TERM
PY=${PYTHON:-python3}; pass=0; fail=0; skip=0
ok()  { pass=$((pass+1)); echo "  ok   $1"; }
bad() { fail=$((fail+1)); echo "  FAIL $1"; }
skp() { skip=$((skip+1)); echo "  skip $1"; }
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then git ls-files --cached --others --exclude-standard > "$T/all"
else find . -type f ! -path './.git/*' | sed 's|^\./||' > "$T/all"; fi
while read -r f; do [ -f "$f" ] && echo "$f"; done < "$T/all" > "$T/text"

echo "1. the package"
FM() { awk 'NR==1 && $0=="---" {f=1; print; next} f {print} f && $0=="---" {exit}' "$1"; }
A=.claude/skills/long-video-editing/SKILL.md; B=.agents/skills/long-video-editing/SKILL.md
FM SKILL.md > "$T/fm"; FM "$A" > "$T/fa"
if grep -q '^name: long-video-editing$' "$T/fm" && cmp -s "$A" "$B" && cmp -s "$T/fm" "$T/fa" && grep -q 'This file is a POINTER' "$A"; then ok "the two pointers are identical and carry SKILL.md's front matter"
else bad "the pointers differ, or describe a skill that has moved on"; fi
named=$(grep -o 'references/[0-9][0-9]-[a-z-]*\.md' SKILL.md | sort -u); there=$(ls references/*.md | sort)
if [ "$named" = "$there" ]; then ok "SKILL.md names every reference, and each exists ($(echo "$there" | wc -l | tr -d ' '))"; else bad "named and present references differ"; fi
broken=""
for d in $(grep -E '\.md$' "$T/text"); do dir=$(dirname "$d")
  for l in $(grep -o '](\([^)#: ]*\))' "$d" | sed 's/^](//; s/)$//'); do [ -e "$dir/$l" ] || broken="$broken $d:$l"; done; done
[ -z "$broken" ] && ok "every relative link resolves" || bad "broken links:$broken"
miss=""
for f in $(cat SKILL.md references/*.md README.md | grep -o -E '(toolkit/)?(tools/[a-z]+\.py|templates/[a-z-]+\.[a-z]+)' | sed 's|^toolkit/||' | sort -u); do [ -f "toolkit/$f" ] || miss="$miss $f"; done
for f in $(cat SKILL.md references/*.md README.md | grep -o -E '`[a-z]+\.py' | tr -d '`' | sort -u); do [ -f "toolkit/tools/$f" ] || miss="$miss $f"; done
[ -z "$miss" ] && ok "every tool and template the pages name exists" || bad "named and missing:$miss"

echo "2. hygiene"
scan() { hits=$(while read -r f; do grep -n -I -E -i -- "$2" "$f" 2>/dev/null | sed "s|^|$f:|"; done < "$T/text" | head -5)
  [ -z "$hits" ] && ok "no $1" || bad "$1: $hits"; }
scan "e-mail address" '[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}'
scan "session id" 'session_[0-9a-z]{16,}'
scan "key or token" '(sk|xi)[_-][a-z0-9]{24,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY'
scan "model identifier" 'claude-[a-z]+-[0-9]|\bo[p]us\b|\bs[o]nnet\b|\bh[a]iku\b|\bgpt-[0-9]|\bgemini-[0-9]'
scan "commit trailer" 'co-[a]uthored-by|claude-[s]ession'
strip() { sed -E 's#Copyright 2026 Zh[e]ng Luo \(Dav[i]es Luo\)##g; s#https://github\.com/dav[i]esluo/(long-)?video-editing-skill##g; /^ *(- )?(family-names: Luo|given-names: Zh[e]ng|alias: Dav[i]es Luo)$/d' "$1"; }
hits=$(while read -r f; do strip "$f" | grep -n -I -i -E 'dav[i]es' | sed "s|^|$f:|"; done < "$T/text" | head -5)
[ -z "$hits" ] && ok "the owner appears only in the credit and the repository's URL" || bad "the owner outside the credit: $hits"
DENY=${VIDEO_SKILL_DENYLIST:-bin/denylist.local}
if [ -f "$DENY" ]; then grep -v -E '^[[:space:]]*(#|$)' "$DENY" > "$T/deny"
  hits=$(while read -r f; do strip "$f" | grep -n -I -i -F -f "$T/deny" | sed "s|^|$f:|"; done < "$T/text" | head -5)
  [ -z "$hits" ] && ok "none of the $(wc -l < "$T/deny" | tr -d ' ') strings of the private deny-list" || bad "deny-listed: $hits"
else ok "no private deny-list given; the general patterns apply"; fi

echo "3. the tools"
nbad=0; for f in $(grep -E '\.json$' "$T/text"); do "$PY" -c "import json,sys; json.load(open(sys.argv[1]))" "$f" 2>/dev/null || nbad=$((nbad+1)); done
[ "$nbad" = 0 ] && ok "every JSON file parses" || bad "$nbad JSON file(s) do not parse"
mkdir "$T/p"; cp -r toolkit/. "$T/p/"
if (cd "$T/p" && sh new-film.sh 01-try >/dev/null && ! sh new-film.sh 01-try 2>/dev/null && "$PY" tools/script.py plan films/01-try >/dev/null && "$PY" tools/script.py prompter films/01-try >/dev/null); then ok "a new film's folder is made once, and its script template reads"
else bad "new-film.sh, or the script template"; fi
if "$PY" -c 'import PIL' 2>/dev/null && "$PY" -c 'import sys; sys.path.insert(0,"toolkit/tools"); import cover; cover.chrome()' 2>/dev/null; then
  "$PY" - "$T/p/films/01-try/thumbnail" <<'PYEOF'
import json, sys
from PIL import Image
d = sys.argv[1]; Image.new('RGBA', (900, 1000), (90, 90, 90, 255)).save(d + '/person.png'); Image.new('RGB', (400, 600), 'red').save(d + '/book.jpg')
c = json.load(open(d + '/cover.json')); del c['fonts']; json.dump(c, open(d + '/cover.json', 'w'))
PYEOF
  if (cd "$T/p" && "$PY" tools/cover.py films/01-try/thumbnail/cover.json > "$T/cover" 2>&1); then ok "the thumbnail template draws, and nothing collides"; else bad "the thumbnail: $(head -3 "$T/cover" | tr '\n' ' ')"; fi
else skp "the thumbnail was not drawn: Chrome or Pillow is missing"; fi
"$PY" bin/selftest_tools.py > "$T/py" 2>&1; grep -E '^  ' "$T/py"
set -- $(sed -n 's/^PY //p' "$T/py")
if [ $# = 3 ]; then pass=$((pass+$1)); fail=$((fail+$2)); skip=$((skip+$3)); else bad "the tool tests did not finish: $(tail -3 "$T/py" | tr '\n' ' ')"; fi
echo; echo "$pass passed, $fail failed, $skip skipped"; [ "$fail" = 0 ]
