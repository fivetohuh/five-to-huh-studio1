#!/bin/bash
# klaarzetten.sh <video.mp4> <meta.json> <niche 0|1|2>  -> zet de video klaar op branch claude/klaar-<niche> (vervangt de vorige)
set -e
V=$(realpath "$1"); M=$(realpath "$2"); N="$3"; case "$N" in 0|1|2) ;; *) echo "FOUT: niche moet 0, 1 of 2 zijn"; exit 1;; esac
python3 - "$M" <<'P'
import json,sys;m=json.load(open(sys.argv[1]));w=[k for k in('id','titel','omschrijving','tags','categorie') if not m.get(k)]
if w or len(m['titel'])>100 or 'publiceer_op' in m:sys.exit('FOUT: meta.json klopt niet, mist of fout: '+(', '.join(w) or 'titel/publiceer_op'))
P
cd "$(dirname "$0")"; U=$(git remote get-url origin); S=$(stat -c %s "$V"); [ "$S" -lt 95000000 ] || { echo "FOUT: te groot: $S"; exit 1; }
T=$(mktemp -d); cp "$V" "$T/video.mp4"; cp "$M" "$T/meta.json"; cd "$T"; git init -q -b klaar
G="git -c user.name=fivetohuh -c user.email=fivetohuh@users.noreply.github.com -c commit.gpgsign=false"
$G add video.mp4 meta.json; $G commit -qm "klaar"; git push -q -f "$U" "klaar:refs/heads/claude/klaar-$N"
[ "$(git ls-remote "$U" "refs/heads/claude/klaar-$N" | cut -f1)" = "$(git rev-parse HEAD)" ] && echo "KLAARGEZET op claude/klaar-$N" || { echo "FOUT: push niet terug te vinden"; exit 1; }
