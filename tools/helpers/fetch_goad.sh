#!/bin/bash
# Fetch Goad sheets of one volume from Wikimedia Commons as 1920-point pictures (the size Wikimedia
# asks automated visitors to use; the 34 MB originals are refused with "429 Too many requests").
# usage: fetch_goad.sh VOLUME(roman) OUTDIR
set -u
VOL="$1"; OUT="$2"; UA="LivingWorldsResearch/0.1 (personal local-history project; curl)"
mkdir -p "$OUT"
# The list of titles goes in OUTDIR/_titles.txt, one per line. The search API refuses this workspace (too many requests);
# the ordinary Special:MediaSearch page does not: see the README for the command.
echo "$(wc -l < "$OUT/_titles.txt") files listed for Vol. $VOL"
[ -f "$OUT/manifest.csv" ] || echo "file|commons_title|bytes|http|fetched_utc" > "$OUT/manifest.csv"
while IFS= read -r T; do
  N=$(python3 -I -c "
import re,sys
t=sys.argv[1]; m=re.search(r'Vol\. (\w+); (Key Plan|sheet [\w-]+)',t)
print(('vol'+m.group(1)+'_'+m.group(2)).lower().replace(' ','')+'.jpg')" "$T")
  [ -s "$OUT/$N" ] && continue
  E=$(python3 -I -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))" "$T")
  R=$(curl -sS -L -m 300 -A "$UA" -o "$OUT/$N" -w "%{http_code}|%{size_download}" "https://commons.wikimedia.org/wiki/Special:FilePath/$E?width=1920")
  echo "$N|$T|${R#*|}|${R%|*}|$(date -u +%Y-%m-%dT%H:%MZ)" >> "$OUT/manifest.csv"
  [ "${R%|*}" = "200" ] || { echo "stopped at $N: http ${R%|*}"; rm -f "$OUT/$N"; exit 1; }
  sleep 4
done < "$OUT/_titles.txt"
echo "done: $(ls "$OUT"/*.jpg | wc -l) pictures, $(du -sm "$OUT" | cut -f1) MB"
