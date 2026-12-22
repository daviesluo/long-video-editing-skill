#!/bin/sh
# Copyright 2026 Zheng Luo (Davies Luo). Licensed under the Apache License 2.0,
# whose text is the LICENSE file of this package. Keep this notice in copies.
#
#   sh new-film.sh 01-slug      a film's folder, from the templates
set -eu
cd "$(dirname "$0")"
n=${1:?usage: sh new-film.sh 01-slug}
[ ! -e "films/$n" ] || { echo "films/$n is already there" >&2; exit 1; }
mkdir -p "films/$n/source-book" "films/$n/reference" "films/$n/takes" "films/$n/thumbnail" "films/$n/out"
for f in film.json script.md verification.md filming-guide.md description.txt; do cp "templates/$f" "films/$n/$f"; done
cp templates/cover.json "films/$n/thumbnail/cover.json"
cp templates/source-book-README.md "films/$n/source-book/README.md"
printf '# The reference film\n\nIts link, whose it is, on what terms it may be used, and how its transcript was fetched.\n' > "films/$n/reference/README.md"
echo "films/$n"
