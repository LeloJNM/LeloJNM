#!/usr/bin/env bash
# Renders art.html to ../assets/*.png (2x, light and dark) with headless Chrome or Edge.
set -euo pipefail
cd "$(dirname "$0")"; here=$(pwd -W 2>/dev/null || pwd); tmp=$(mktemp -d)
export CHROME="${CHROME:-/c/Program Files/Google/Chrome/Application/chrome.exe}"
[ -x "$CHROME" ] || CHROME="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
export here tmp
shot(){ id=${1%%-*}; size=400,300; [ "$id" = hero ] && size=846,300
 timeout 40 "$CHROME" --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --user-data-dir="$(cygpath -m "$tmp" 2>/dev/null || echo "$tmp")/$1" --force-device-scale-factor=2 --default-background-color=00000000 --virtual-time-budget=3000 --window-size=$size --screenshot="$here/../assets/$1.png" "file:///$here/art.html#$1" >/dev/null 2>&1; }
export -f shot
printf '%s\n' {hero,hero-pt,robot,grantrack,inventory,flight,flight-pt}-{light,dark} | xargs -P 4 -I{} bash -c 'shot {}'
