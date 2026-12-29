#!/bin/bash
# klaarzetten.sh <video.mp4> <meta.json> <niche 0|1|2>  -> zet de video klaar op branch claude/klaar-<niche> (vervangt de vorige)
# klaarzetten.sh <video.mp4> <meta.json> voorbeeld-<id> -> alleen bekijken, op branch claude/voorbeeld-<id>, wordt nooit vanzelf geupload
set -e
# klaarzetten.sh werk <niche> <map> <stap> | terug <niche> | wis <niche>  -> halfaf werk bewaren, ophalen of weghalen (branch claude/voorbeeld-werk-<niche>)
if [ "$1" = werk ] || [ "$1" = terug ] || [ "$1" = wis ]; then
  case "$2" in 0|1|2) ;; *) echo "FOUT: niche moet 0, 1 of 2 zijn"; exit 1;; esac
  cd "$(dirname "$0")"; U=$(git remote get-url origin); B="claude/voorbeeld-werk-$2"; H="$PWD"
  if [ "$1" = wis ]; then # een branch weghalen mislukte soms stil; leeg overschrijven kan altijd
    T=$(mktemp -d); echo leeg > "$T/map.txt"; cd "$T"; git init -q -b werk; git add -A
    git -c user.name=fivetohuh -c user.email=fivetohuh@users.noreply.github.com -c commit.gpgsign=false commit -qm leeg; git push -q -f "$U" "werk:refs/heads/$B" && echo "werk weg" || echo "LET OP: werk niet gewist"; exit 0
  fi
  if [ "$1" = terug ]; then
    git fetch -q origin "$B" 2>/dev/null || { echo "GEEN WERK: begin gewoon"; exit 0; }
    A=$(( ($(date +%s) - $(git log -1 --format=%ct FETCH_HEAD)) / 3600 )); [ "$A" -lt 24 ] || { echo "GEEN WERK: te oud"; exit 0; }
    M=$(git show FETCH_HEAD:map.txt); [ "$M" != leeg ] || { echo "GEEN WERK: begin gewoon"; exit 0; }; [[ "$M" =~ ^[A-Za-z0-9-]+$ ]] || { echo "GEEN WERK: naam klopt niet"; exit 0; }
    mkdir -p "videos/$M"; git archive FETCH_HEAD | tar x -C "videos/$M"; echo "WERK GEVONDEN: videos/$M, ga verder bij stap $(cat "videos/$M/stap.txt")"; exit 0
  fi
  T=$(mktemp -d); for f in video.json maak.py kijkers.json oordeel.json; do [ -f "$3/$f" ] && cp "$3/$f" "$T/"; done; [ -d "$3/proef" ] && cp -r "$3/proef" "$T/"
  basename "$3" > "$T/map.txt"; echo "${4:-6}" > "$T/stap.txt"; cd "$T"; git init -q -b werk; git add -A
  git -c user.name=fivetohuh -c user.email=fivetohuh@users.noreply.github.com -c commit.gpgsign=false commit -qm werk; git push -q -f "$U" "werk:refs/heads/$B"; echo "WERK BEWAARD"; exit 0
fi
V=$(realpath "$1"); M=$(realpath "$2"); N="$3"; case "$N" in 0|1|2) B="claude/klaar-$N";; voorbeeld-*) [[ "$N" =~ ^voorbeeld-[a-z0-9-]+$ ]] || { echo "FOUT: naam"; exit 1; }; B="claude/$N";; *) echo "FOUT: niche moet 0, 1 of 2 zijn, of voorbeeld-<id>"; exit 1;; esac
python3 - "$M" <<'P'
import json,sys;m=json.load(open(sys.argv[1]));w=[k for k in('id','titel','omschrijving','tags','categorie') if not m.get(k)]
if w or len(m['titel'])>100 or 'publiceer_op' in m:sys.exit('FOUT: meta.json klopt niet, mist of fout: '+(', '.join(w) or 'titel/publiceer_op'))
P
cd "$(dirname "$0")"; H="$PWD"; U=$(git remote get-url origin); S=$(stat -c %s "$V"); [ "$S" -lt 95000000 ] || { echo "FOUT: te groot: $S"; exit 1; }
T=$(mktemp -d); cp "$V" "$T/video.mp4"; cp "$M" "$T/meta.json"; J="$(dirname "$V")/video.json"; [ -f "$J" ] && [ "${N#voorbeeld-}" = "$N" ] && cp "$J" "$T/video.json"; cd "$T"; git init -q -b klaar
G="git -c user.name=fivetohuh -c user.email=fivetohuh@users.noreply.github.com -c commit.gpgsign=false"
$G add -A; $G commit -qm "klaar"; git push -q -f "$U" "klaar:refs/heads/$B"
[ "$(git ls-remote "$U" "refs/heads/$B" | cut -f1)" = "$(git rev-parse HEAD)" ] && { echo "KLAARGEZET op $B"; echo "LINK https://raw.githubusercontent.com/$(echo "$U" | sed -E "s#.*[:/]([^/]+/[^/]+)\$#\1#; s#\.git\$##")/$B/video.mp4"; } || { echo "FOUT: push niet terug te vinden"; exit 1; }
# deze video is af: bewaard halfaf werk van dezelfde video opruimen, anders begint een volgende ronde er opnieuw aan
cd "$H"; W=$(basename "$(dirname "$V")")
for n in 0 1 2; do git fetch -q origin "claude/voorbeeld-werk-$n" 2>/dev/null && [ "$(git show FETCH_HEAD:map.txt 2>/dev/null)" = "$W" ] && bash klaarzetten.sh wis "$n"; done; exit 0
