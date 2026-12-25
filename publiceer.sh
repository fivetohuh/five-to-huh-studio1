#!/bin/bash
# publiceer.sh <video.mp4> <id>  -> openbare link  (overschrijft de vorige video op branch claude/uit)
set -e
cd "$(dirname "$0")"; U=$(git remote get-url origin); P=$(echo "$U" | sed -E 's#.*[/:]([^/]+/[^/]+)$#\1#; s#\.git$##')
S=$(stat -c %s "$1"); [ "$S" -lt 95000000 ] || { echo "te groot: $S"; exit 1; }
T=$(mktemp -d); cp "$1" "$T/video.mp4"; cd "$T"; git init -q -b uit
git -c user.name=fivetohuh -c user.email=fivetohuh@users.noreply.github.com -c commit.gpgsign=false add video.mp4
git -c user.name=fivetohuh -c user.email=fivetohuh@users.noreply.github.com -c commit.gpgsign=false commit -qm "$2"
git push -q -f "$U" "uit:claude/uit"; H=$(git rev-parse HEAD); L="https://raw.githubusercontent.com/$P/$H/video.mp4"
for i in 1 2 3 4 5 6; do C=$(curl -s -o /dev/null -w '%{http_code} %{size_download}' "$L"); [ "$C" = "200 $S" ] && { echo "$L"; exit; }; sleep 5; done; echo "link werkt niet: $C $L"; exit 1
