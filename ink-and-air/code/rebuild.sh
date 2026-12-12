#!/bin/sh
# Rebuild from the repository, or pass --stored to use the JSON distributed on the album.
set -eu
cd "$(dirname "$0")"/..
python3 code/build_player.py --studio "$@"
if [ "${1:-}" = "--stored" ]; then
    python3 code/editions.py
else
    python3 code/editions.py --xml
fi
python3 code/check_midi.py
python3 code/check_scores.py
bash code/build.sh
python3 code/make.py ink --stored
python3 code/make.py air --stored
python3 code/make.py air 29f 31f --stored
python3 code/records.py
python3 code/paths.py
python3 code/audit.py
